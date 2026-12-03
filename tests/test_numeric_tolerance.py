"""Exposure validation must precede numeric scoring on both public axes."""

from __future__ import annotations

import copy
import csv
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def write_rows(path, records):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(records)


def load_tool(filename):
    spec = importlib.util.spec_from_file_location(filename, ROOT / "tools" / (filename + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class NumericToleranceTests(unittest.TestCase):
    def setUp(self):
        base_a = ROOT / "tutorial/example_scoring"
        base_b = ROOT / "tutorial/example_representation_scoring"
        self.a = load_tool("score_participant")
        self.b = load_tool("score_representation")
        self.truth = read_rows(ROOT / "oracle/primitive_truth_tables/global_truth.tsv")
        self.namespace = read_rows(ROOT / "benchmark/reference_tree/branch_namespace.tsv")
        self.certification = read_rows(ROOT / "benchmark/representation_controls/representation_certification.tsv")
        self.cases = {
            "a": (read_rows(base_a / "pass_output.tsv"), read_rows(base_a / "pass_exposure.tsv")),
            "b": (read_rows(base_b / "rep_pass_equivalent.tsv"), read_rows(base_b / "rep_pass_exposure.tsv")),
        }
        self.baseline_b = read_rows(base_b / "rep_pass_baseline.tsv")

    def score(self, axis, output, exposure):
        if axis == "a":
            return self.a.score_rows(self.truth, output, exposure)
        return self.b.score_rows(self.namespace, self.baseline_b, output,
                                 self.certification, exposure, "display_root_shift_true")

    def test_both_api_entry_points_reject_invalid_declarations(self):
        invalid = ("Inf", "-Inf", "Infinity", "NaN", "-1", "-0.01", "-1e-9999", "1e9999",
                   "", "not-a-number", None, True, 1, 0.0)
        for axis, (output, original) in self.cases.items():
            for token in invalid:
                with self.subTest(axis=axis, tolerance=token):
                    exposure = copy.deepcopy(original)
                    exposure[0]["numeric_tolerance"] = token
                    with self.assertRaisesRegex(ValueError, "numeric_tolerance.*finite, nonnegative") as caught:
                        self.score(axis, output, exposure)
                    self.assertEqual(type(caught.exception).__name__, "SubmissionValidationError")
            exposure = copy.deepcopy(original)
            del exposure[0]["numeric_tolerance"]
            with self.subTest(axis=axis, tolerance="missing"):
                with self.assertRaisesRegex(ValueError, "numeric_tolerance"):
                    self.score(axis, output, exposure)

    def test_axis_b_loader_reuses_exception_identity_only_for_same_root(self):
        with tempfile.TemporaryDirectory() as directory:
            roots = []
            for marker in ("first", "second"):
                root = Path(directory) / marker
                (root / "tools").mkdir(parents=True)
                (root / "tools/score_participant.py").write_text(
                    f"MARKER = {marker!r}\nclass SubmissionValidationError(ValueError): pass\n",
                    encoding="utf-8",
                )
                roots.append(root)
            first = self.b.load_axis_a_module(roots[0])
            again = self.b.load_axis_a_module(roots[0])
            self.assertIs(first.SubmissionValidationError, again.SubmissionValidationError)
            second = self.b.load_axis_a_module(roots[1])
            self.assertEqual(second.MARKER, "second")
            self.assertIsNot(first.SubmissionValidationError, second.SubmissionValidationError)
            self.assertEqual(self.b.load_axis_a_module(roots[0]).MARKER, "first")

    def test_zero_and_positive_tolerances_preserve_scoring(self):
        for axis, (original_output, original_exposure) in self.cases.items():
            for token in ("0", "-0", "1e-9"):
                with self.subTest(axis=axis, tolerance=token):
                    exposure = copy.deepcopy(original_exposure)
                    exposure[0]["numeric_tolerance"] = token
                    scored = self.score(axis, original_output, exposure)
                    self.assertTrue(all(row["disposition"] == "PASS" for row in scored))
                    output = copy.deepcopy(original_output)
                    target = next(row for row in output if row["output_status"] == "numeric")
                    target["output_value"] = "9999"
                    scored = self.score(axis, output, exposure)
                    self.assertEqual(sum(row["numeric_disposition"] == "FAIL" for row in scored), 1)

            # A declared positive tolerance still admits a smaller finite
            # difference; zero does not silently become a default tolerance.
            output = copy.deepcopy(original_output)
            target = next(row for row in output if row["output_status"] == "numeric")
            target["output_value"] = str(float(target["output_value"]) + 0.25)
            for token, failures in (("0", 1), ("0.5", 0)):
                exposure = copy.deepcopy(original_exposure)
                exposure[0]["numeric_tolerance"] = token
                scored = self.score(axis, output, exposure)
                self.assertEqual(sum(row["numeric_disposition"] == "FAIL" for row in scored), failures)

    def command(self, axis, folder):
        args = [sys.executable, str(ROOT / "tools" / (
            "score_participant.py" if axis == "a" else "score_representation.py"))]
        if axis == "a":
            args += ["--truth", str(ROOT / "oracle/primitive_truth_tables/global_truth.tsv"),
                     "--input", str(folder / "output.tsv")]
        else:
            args += ["--namespace", str(ROOT / "benchmark/reference_tree/branch_namespace.tsv"),
                     "--baseline-output", str(ROOT / "tutorial/example_representation_scoring/rep_pass_baseline.tsv"),
                     "--equivalent-output", str(folder / "output.tsv"),
                     "--certification", str(ROOT / "benchmark/representation_controls/representation_certification.tsv"),
                     "--representation-id", "display_root_shift_true"]
        return args + ["--exposure", str(folder / "exposure.tsv"),
                       "--cell-output", str(folder / "cells.tsv"),
                       "--summary-output", str(folder / "summary.tsv")]

    def test_both_clis_reject_bad_tolerances_without_scoring(self):
        for axis, (output, original) in self.cases.items():
            for token in ("Inf", "NaN", "-1", "-1e-9999", "1e9999", "garbage"):
                with self.subTest(axis=axis, tolerance=token), tempfile.TemporaryDirectory() as directory:
                    folder = Path(directory)
                    exposure = copy.deepcopy(original)
                    exposure[0]["numeric_tolerance"] = token
                    write_rows(folder / "exposure.tsv", exposure)
                    write_rows(folder / "output.tsv", output)
                    result = subprocess.run(self.command(axis, folder), text=True, capture_output=True)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn("numeric_tolerance", result.stderr)
                    self.assertIn("finite, nonnegative", result.stderr)
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertFalse((folder / "cells.tsv").exists())
                    self.assertFalse((folder / "summary.tsv").exists())

    def test_both_clis_report_numeric_failure_at_legal_tolerance(self):
        for axis, (original_output, original_exposure) in self.cases.items():
            for token, corrupt in (("0", False), ("1e-9", False), ("1e-9", True)):
                with self.subTest(axis=axis, tolerance=token, corrupt=corrupt), tempfile.TemporaryDirectory() as directory:
                    folder = Path(directory)
                    output = copy.deepcopy(original_output)
                    exposure = copy.deepcopy(original_exposure)
                    exposure[0]["numeric_tolerance"] = token
                    if corrupt:
                        next(row for row in output if row["output_status"] == "numeric")["output_value"] = "9999"
                    write_rows(folder / "exposure.tsv", exposure)
                    write_rows(folder / "output.tsv", output)
                    result = subprocess.run(self.command(axis, folder), text=True, capture_output=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    scored = read_rows(folder / "cells.tsv")
                    self.assertEqual(sum(row["numeric_disposition"] == "FAIL" for row in scored), int(corrupt))
                    self.assertTrue((folder / "summary.tsv").exists())


if __name__ == "__main__":
    unittest.main()
