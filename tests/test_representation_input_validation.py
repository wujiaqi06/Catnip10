"""Malformed leaf identities must not become equivalent weighted split sets."""

from __future__ import annotations

import csv
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALID = "(a:1,b:2,c:3);\n"
INVALID = {
    "repeated_sibling": ("(a:1,a:1,b:2,c:3);\n", "Duplicate terminal taxon"),
    "repeated_sibling_different_length": ("(a:1,a:9,b:2,c:3);\n", "Duplicate terminal taxon"),
    "repeated_across_subtrees": ("((a:1,b:2):4,a:1,c:3);\n", "Duplicate terminal taxon"),
    "missing_label": ("(:1,b:2,c:3);\n", "terminal node has no label"),
    "blank_label": ("(  :1,b:2,c:3);\n", "terminal node has no label"),
}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class RepresentationInputValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.splits = load_module(
            "catnip10_tip_validation", ROOT / "oracle/graph_contraction/canonical_splits.py")
        cls.certifier = load_module(
            "catnip10_certifier_tip_validation", ROOT / "tools/certify_representations.py")

    def test_parser_rejects_repeated_and_missing_tips(self):
        for name, (newick, message) in INVALID.items():
            with self.subTest(case=name), self.assertRaisesRegex(ValueError, message):
                self.splits.NewickParser(newick).parse()

    def test_direct_tree_consumers_validate_before_set_normalization(self):
        Node = self.splits.Node
        duplicate = Node(children=[Node(label="a", length=1),
                                   Node(label="a", length=1),
                                   Node(label="b", length=2)])
        missing = Node(children=[Node(label=" ", length=1), Node(label="b", length=2)])
        for consumer in (self.splits.tip_set, self.splits.weighted_splits,
                         self.splits.labeled_splits, self.splits.display_root_signature):
            for name, node, message in (("duplicate", duplicate, "Duplicate terminal taxon"),
                                        ("missing", missing, "terminal node has no label")):
                with self.subTest(consumer=consumer.__name__, case=name):
                    with self.assertRaisesRegex(ValueError, message):
                        consumer(node)

    def test_certification_rejects_invalid_baseline_and_observed(self):
        for role in ("baseline", "observed"):
            for name, (invalid, message) in INVALID.items():
                with self.subTest(role=role, case=name), tempfile.TemporaryDirectory() as directory:
                    paths = {key: Path(directory) / (key + ".nwk") for key in ("baseline", "observed")}
                    for key, path in paths.items():
                        path.write_text(invalid if key == role else VALID, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, message) as caught:
                        self.splits.certify_representation(paths["baseline"], paths["observed"])
                    self.assertIn(str(paths[role]), str(caught.exception))

    def write_manifest(self, folder):
        # These are the booleans which the old implementation produced for the
        # invalid repeated-tip control. Supplying them must not bypass validation.
        fields = ["representation_id", "newick_file", "serialization_changed", "child_order_changed",
                  "actual_display_root_shift", "tips_equivalent", "splits_equivalent",
                  "split_lengths_equivalent"]
        path = folder / "manifest.tsv"
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerow(dict(zip(fields, ["baseline", "baseline.nwk", "FALSE", "FALSE", "FALSE",
                                                "TRUE", "TRUE", "TRUE"])))
            writer.writerow(dict(zip(fields, ["candidate", "observed.nwk", *(["TRUE"] * 6)])))
        return path

    def test_cli_rejects_invalid_inputs_without_publishing_certification(self):
        for role in ("baseline", "observed"):
            for name, (invalid, message) in INVALID.items():
                with self.subTest(role=role, case=name), tempfile.TemporaryDirectory() as directory:
                    folder = Path(directory)
                    for key in ("baseline", "observed"):
                        (folder / (key + ".nwk")).write_text(invalid if key == role else VALID, encoding="utf-8")
                    manifest = self.write_manifest(folder)
                    output = folder / "certification.tsv"
                    argv = [sys.executable, str(ROOT / "tools/certify_representations.py"),
                            "--manifest", str(manifest), "--output", str(output)]
                    result = subprocess.run(argv, text=True, capture_output=True)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn(message, result.stderr)
                    self.assertIn(role + ".nwk", result.stderr)
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertFalse(output.exists())
                    # An old table is not truncated on rejected input either.
                    sentinel = b"prior certification retained\n"
                    output.write_bytes(sentinel)
                    again = subprocess.run(argv, text=True, capture_output=True)
                    self.assertEqual(again.returncode, 2, again.stderr)
                    self.assertEqual(output.read_bytes(), sentinel)

    def test_valid_child_order_rotation_and_public_certificates_are_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            baseline = Path(directory) / "baseline.nwk"
            rotated = Path(directory) / "rotated.nwk"
            baseline.write_text(VALID, encoding="utf-8")
            rotated.write_text("(c:3,a:1,b:2);\n", encoding="utf-8")
            result = self.splits.certify_representation(baseline, rotated)
            self.assertEqual(result, {
                "serialization_changed": True, "child_order_changed": True,
                "actual_display_root_shift": False, "tips_equivalent": True,
                "splits_equivalent": True, "split_lengths_equivalent": True,
            })
        controls = ROOT / "benchmark/representation_controls"
        computed = self.certifier.certify(ROOT, controls / "representation_manifest.tsv")
        with (controls / "representation_certification.tsv").open(encoding="utf-8", newline="") as stream:
            committed = list(csv.DictReader(stream, delimiter="\t"))
        self.assertEqual(computed, committed)
        by_id = {row["representation_id"]: row for row in computed}
        self.assertEqual(by_id["display_root_shift_true"]["actual_display_root_shift"], "TRUE")
        self.assertEqual(by_id["display_root_shift_request_noop"]["actual_display_root_shift"], "FALSE")


if __name__ == "__main__":
    unittest.main()
