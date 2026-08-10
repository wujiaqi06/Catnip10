from __future__ import annotations

import copy
import csv
import hashlib
import importlib.util
import re
import sys
import unittest
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def rows(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def axis_a():
    return load_module("catnip10_test_axis_a", ROOT / "tools" / "score_participant.py")


def axis_b():
    return load_module("catnip10_test_axis_b", ROOT / "tools" / "score_representation.py")


class CleanroomContractTests(unittest.TestCase):
    def test_reference_axis(self):
        table = rows(ROOT / "benchmark" / "reference_tree" / "branch_namespace.tsv")
        self.assertEqual(len(table), 17)
        self.assertEqual({r["coordinate_id"] for r in table}, {f"B{i}" for i in range(1, 18)})
        self.assertEqual(len({r["canonical_split_key"] for r in table}), 17)

    def test_truth_tables_follow_formal_state_contract(self):
        namespace = {
            r["coordinate_id"]: r["canonical_split_key"]
            for r in rows(ROOT / "benchmark" / "reference_tree" / "branch_namespace.tsv")
        }
        expected_counts = {
            "global_truth.tsv": Counter({"OBSERVED_PRIMITIVE": 72, "NA_STRUCT": 39, "NA_FUSE": 25}),
            "local_truth.tsv": Counter({"OBSERVED_PRIMITIVE": 69, "NA_STRUCT": 43, "NA_FUSE": 24}),
        }
        for name in ("global_truth.tsv", "local_truth.tsv"):
            table = rows(ROOT / "oracle" / "primitive_truth_tables" / name)
            self.assertEqual(len(table), 136)
            self.assertEqual(Counter(row["state"] for row in table), expected_counts[name])
            for row in table:
                self.assertIn(row["state"], {"OBSERVED_PRIMITIVE", "NA_FUSE", "NA_STRUCT", "NA_TOPO"})
                self.assertEqual(row["canonical_split_key"], namespace[row["coordinate_id"]])
                if row["state"] == "OBSERVED_PRIMITIVE":
                    float(row["expected_value"])
                else:
                    self.assertEqual(row["expected_value"], "NA")
                if row["state"] == "NA_FUSE":
                    self.assertTrue(row["composite_id"])
                    self.assertIn(row["coordinate_id"], row["composite_members"].split(","))

    def test_representation_certification_is_computed(self):
        certifier = load_module(
            "catnip10_test_certifier", ROOT / "tools" / "certify_representations.py"
        )
        manifest_path = ROOT / "benchmark" / "representation_controls" / "representation_manifest.tsv"
        computed = certifier.certify(ROOT, manifest_path)
        committed = rows(ROOT / "benchmark" / "representation_controls" / "representation_certification.tsv")
        self.assertEqual(computed, committed)
        by_id = {row["representation_id"]: row for row in committed}
        noop = by_id["display_root_shift_request_noop"]
        self.assertEqual(noop["serialization_changed"], "TRUE")
        self.assertEqual(noop["actual_display_root_shift"], "FALSE")
        true_shift = by_id["display_root_shift_true"]
        self.assertEqual(true_shift["serialization_changed"], "TRUE")
        self.assertEqual(true_shift["actual_display_root_shift"], "TRUE")
        self.assertEqual(true_shift["strict_equivalence"], "TRUE")

    def test_participant_matrices(self):
        for path in (ROOT / "participants").glob("method_*/normalized_outputs/*_matrix.tsv"):
            table = rows(path)
            self.assertEqual(len(table), 8)
            self.assertEqual(set(table[0]) - {"scenario_id", "step_id"}, {f"B{i}" for i in range(1, 18)})

    def test_axis_a_complete_pass_fail_and_not_exposed(self):
        scorer = axis_a()
        truth = rows(ROOT / "oracle" / "primitive_truth_tables" / "global_truth.tsv")
        base = ROOT / "tutorial" / "example_scoring"
        passed = scorer.score_rows(truth, rows(base / "pass_output.tsv"), rows(base / "pass_exposure.tsv"))
        self.assertEqual(len(passed), 136)
        self.assertTrue(all(row["disposition"] == "PASS" for row in passed))
        failed = scorer.score_rows(truth, rows(base / "fail_output.tsv"), rows(base / "fail_exposure.tsv"))
        self.assertEqual(Counter(row["disposition"] for row in failed), Counter({"PASS": 135, "FAIL": 1}))
        not_exposed = scorer.score_rows(
            truth, rows(base / "not_exposed_output.tsv"), rows(base / "not_exposed_exposure.tsv")
        )
        self.assertEqual(len(not_exposed), 1)
        self.assertEqual(not_exposed[0]["adapter_validation_disposition"], "PASS")
        self.assertEqual(not_exposed[0]["identity_disposition"], "NOT-EXPOSED")
        self.assertEqual(not_exposed[0]["disposition"], "NOT-EXPOSED")

    def test_axis_a_missing_row_rejected(self):
        scorer = axis_a()
        base = ROOT / "tutorial" / "example_scoring"
        truth = rows(ROOT / "oracle" / "primitive_truth_tables" / "global_truth.tsv")
        output = rows(base / "pass_output.tsv")[:-1]
        with self.assertRaises(scorer.SubmissionValidationError):
            scorer.score_rows(truth, output, rows(base / "pass_exposure.tsv"))

    def test_axis_a_duplicate_key_rejected(self):
        scorer = axis_a()
        base = ROOT / "tutorial" / "example_scoring"
        truth = rows(ROOT / "oracle" / "primitive_truth_tables" / "global_truth.tsv")
        output = rows(base / "pass_output.tsv")
        output.append(copy.deepcopy(output[0]))
        with self.assertRaises(scorer.SubmissionValidationError):
            scorer.score_rows(truth, output, rows(base / "pass_exposure.tsv"))

    def test_axis_a_unknown_key_rejected(self):
        scorer = axis_a()
        base = ROOT / "tutorial" / "example_scoring"
        truth = rows(ROOT / "oracle" / "primitive_truth_tables" / "global_truth.tsv")
        output = rows(base / "pass_output.tsv")
        output[0] = copy.deepcopy(output[0])
        output[0]["canonical_split_key"] = "unknown||canonical,split"
        with self.assertRaises(scorer.SubmissionValidationError):
            scorer.score_rows(truth, output, rows(base / "pass_exposure.tsv"))

    def test_axis_b_synthetic_cases(self):
        scorer = axis_b()
        base = ROOT / "tutorial" / "example_representation_scoring"
        namespace = rows(ROOT / "benchmark" / "reference_tree" / "branch_namespace.tsv")
        certification = rows(
            ROOT / "benchmark" / "representation_controls" / "representation_certification.tsv"
        )
        cases = {
            "rep_pass": Counter({"PASS": 17}),
            "rep_fail_availability": Counter({"PASS": 16, "FAIL": 1}),
            "rep_fail_numeric": Counter({"PASS": 16, "FAIL": 1}),
            "rep_not_exposed": Counter({"NOT-EXPOSED": 1}),
        }
        for case, expected in cases.items():
            scored = scorer.score_rows(
                namespace,
                rows(base / f"{case}_baseline.tsv"),
                rows(base / f"{case}_equivalent.tsv"),
                certification,
                rows(base / f"{case}_exposure.tsv"),
                "display_root_shift_true",
            )
            self.assertEqual(Counter(row["disposition"] for row in scored), expected)

    def test_axis_b_numeric_unavailable_in_both_representations_is_not_exposed(self):
        scorer = axis_b()
        base = ROOT / "tutorial" / "example_representation_scoring"
        namespace = rows(ROOT / "benchmark" / "reference_tree" / "branch_namespace.tsv")
        certification = rows(
            ROOT / "benchmark" / "representation_controls" / "representation_certification.tsv"
        )
        baseline = rows(base / "rep_pass_baseline.tsv")
        equivalent = rows(base / "rep_pass_equivalent.tsv")
        for record in (baseline[0], equivalent[0]):
            record["output_status"] = "missing"
            record["output_value"] = "NA"
        scored = scorer.score_rows(
            namespace,
            baseline,
            equivalent,
            certification,
            rows(base / "rep_pass_exposure.tsv"),
            "display_root_shift_true",
        )
        changed = next(row for row in scored if row["canonical_split_key"] == baseline[0]["canonical_split_key"])
        self.assertEqual(changed["availability_disposition"], "PASS")
        self.assertEqual(changed["numeric_disposition"], "NOT-EXPOSED")
        self.assertEqual(changed["disposition"], "PASS")

    def test_axis_b_noop_not_misclassified_as_true_shift(self):
        scorer = axis_b()
        base = ROOT / "tutorial" / "example_representation_scoring"
        namespace = rows(ROOT / "benchmark" / "reference_tree" / "branch_namespace.tsv")
        certification = rows(
            ROOT / "benchmark" / "representation_controls" / "representation_certification.tsv"
        )
        with self.assertRaises(ValueError):
            scorer.score_rows(
                namespace,
                rows(base / "rep_pass_baseline.tsv"),
                rows(base / "rep_pass_equivalent.tsv"),
                certification,
                rows(base / "rep_pass_exposure.tsv"),
                "display_root_shift_request_noop",
            )

    def test_axis_b_requires_strict_equivalence_certification(self):
        scorer = axis_b()
        base = ROOT / "tutorial" / "example_representation_scoring"
        namespace = rows(ROOT / "benchmark" / "reference_tree" / "branch_namespace.tsv")
        certification = rows(
            ROOT / "benchmark" / "representation_controls" / "representation_certification.tsv"
        )
        altered = copy.deepcopy(certification)
        for row in altered:
            if row["representation_id"] == "display_root_shift_true":
                row["strict_equivalence"] = "FALSE"
        with self.assertRaises(ValueError):
            scorer.score_rows(
                namespace,
                rows(base / "rep_pass_baseline.tsv"),
                rows(base / "rep_pass_equivalent.tsv"),
                altered,
                rows(base / "rep_pass_exposure.tsv"),
                "display_root_shift_true",
            )

    def test_public_ledgers_separate_adapter_and_conformance(self):
        scorer = axis_a()
        allowed = {"PASS", "FAIL", "NOT-EXPOSED", "UNRESOLVED"}
        for method, expected_rows in (("method_A", 272), ("method_B", 544)):
            table = rows(ROOT / "participants" / method / "audit_cells.tsv")
            self.assertEqual(len(table), expected_rows)
            self.assertEqual(set(table[0]), set(scorer.CELL_FIELDS))
            self.assertTrue({row["disposition"] for row in table} <= allowed)
            self.assertTrue(all(row["adapter_validation_disposition"] == "PASS" for row in table))
        method_a = rows(ROOT / "participants" / "method_A" / "audit_cells.tsv")
        self.assertTrue(all(row["identity_disposition"] == "PASS" for row in method_a))
        method_b = rows(ROOT / "participants" / "method_B" / "audit_cells.tsv")
        self.assertTrue(all(row["identity_disposition"] == "NOT-EXPOSED" for row in method_b))
        self.assertTrue(all(row["disposition"] == "NOT-EXPOSED" for row in method_b))

    def test_committed_ledgers_reproduce(self):
        scorer = axis_a()
        truth = rows(ROOT / "oracle" / "primitive_truth_tables" / "global_truth.tsv")
        truth += rows(ROOT / "oracle" / "primitive_truth_tables" / "local_truth.tsv")
        for method in ("method_A", "method_B"):
            base = ROOT / "participants" / method
            observed = rows(base / "audit_cells.tsv")
            rebuilt = scorer.score_rows(
                truth,
                rows(base / "normalized_outputs" / "participant_output_long.tsv"),
                rows(base / "exposure_profile.tsv"),
            )
            self.assertEqual(rebuilt, observed)

    def test_release_manifest(self):
        manifest_path = ROOT / "provenance_public" / "release_manifest.tsv"
        for row in rows(manifest_path):
            path = ROOT / row["relative_path"]
            self.assertTrue(path.is_file(), row["relative_path"])
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), row["sha256"])

    def test_no_absolute_user_paths_or_foreign_repository_urls(self):
        user_path = re.compile(r"/(?:Users|home)/[^/\s]+/")
        github_repository = re.compile(r"https?://(?:www\.)?github\.com/([^/\s]+/[^/\s?#)\]}>\"']+)")
        allowed_repositories = {"wujiaqi06/Catnip10", "wujiaqi06/SplitAligner"}
        for path in ROOT.rglob("*"):
            relative = path.relative_to(ROOT)
            if ".git" in relative.parts or "__pycache__" in relative.parts:
                continue
            if not path.is_file() or path.suffix.lower() in {".pyc", ".png", ".jpg", ".jpeg", ".pdf"}:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertIsNone(user_path.search(text), str(path))
            for match in github_repository.finditer(text):
                self.assertIn(match.group(1).removesuffix(".git"), allowed_repositories, str(path))


if __name__ == "__main__":
    unittest.main()
