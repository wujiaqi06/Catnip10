"""A numerical PASS requires finite operands and a valid tolerance."""
from __future__ import annotations

import csv
import importlib.util
import math
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tools' / (name + '.py'))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def rows(path):
    with path.open(encoding='utf-8', newline='') as handle:
        return list(csv.DictReader(handle, delimiter='\t'))


class NumericFinitenessTests(unittest.TestCase):
    def setUp(self):
        self.a = module('score_participant')
        self.b = module('score_representation')

    def score(self, axis, left, right, tolerance):
        left = {'output_status': 'numeric', 'output_value': left}
        if axis == 'a':
            return self.a.score_numeric(left, {'state': 'OBSERVED_PRIMITIVE',
                                               'expected_value': right}, True, tolerance)
        return self.b.score_numeric(left, {'output_status': 'numeric',
                                           'output_value': right}, True, True, tolerance)

    def test_nonfinite_operands_never_pass_even_with_bypassed_exposure_validation(self):
        for axis in ('a', 'b'):
            for bad in ('inf', '-inf', 'nan', '1e9999'):
                for left, right in ((bad, '1'), ('1', bad), (bad, bad)):
                    for tol in (0, 1e-9, float('inf')):
                        with self.subTest(axis=axis, left=left, right=right, tol=tol):
                            self.assertEqual(self.score(axis, left, right, tol), 'FAIL')

    def test_invalid_tolerance_does_not_pass_direct_calls(self):
        for axis in ('a', 'b'):
            for tol in (float('inf'), -float('inf'), float('nan'), -1.0):
                with self.subTest(axis=axis, tolerance=tol):
                    self.assertEqual(self.score(axis, '1', '1', tol), 'FAIL')

    def test_finite_boundary_and_zero_policy_is_unchanged(self):
        for axis in ('a', 'b'):
            for left, right, tol, expected in (
                ('0', '-0', 0.0, 'PASS'), ('-2', '-2', 0.0, 'PASS'),
                ('1', repr(math.nextafter(1.0, 2.0)), 0.0, 'FAIL'),
                ('1', '1.25', .25, 'PASS'),
                ('1', '1.25', math.nextafter(.25, 0), 'FAIL'),
                ('1e308', '-1e308', 1e308, 'FAIL'),
            ):
                with self.subTest(axis=axis, left=left, right=right, tolerance=tol):
                    self.assertEqual(self.score(axis, left, right, tol), expected)

    def test_exposure_and_missingness_dispositions_are_preserved(self):
        invalid = {'output_status': 'numeric', 'output_value': 'inf'}
        truth = {'state': 'OBSERVED_PRIMITIVE', 'expected_value': '1'}
        self.assertEqual(self.a.score_numeric(invalid, truth, False, 0), 'NOT-EXPOSED')
        self.assertEqual(self.b.score_numeric(invalid, invalid, False, True, 0), 'NOT-EXPOSED')
        self.assertEqual(self.b.score_numeric(invalid, invalid, True, False, 0), 'NOT-EXPOSED')
        absent = {'output_status': 'absent', 'output_value': 'NA'}
        self.assertEqual(self.a.score_numeric(absent, {'state': 'NA_STRUCT'}, True, 0), 'PASS')
        self.assertEqual(self.b.score_numeric(absent, absent, True, True, 0), 'NOT-EXPOSED')
        self.assertEqual(self.b.score_numeric(absent, invalid, True, True, 0), 'UNRESOLVED')
        malformed = {'output_status': 'numeric', 'output_value': 'not-a-number'}
        self.assertEqual(self.a.score_numeric(malformed, truth, True, 0), 'FAIL')
        self.assertEqual(self.b.score_numeric(malformed, invalid, True, True, 0), 'UNRESOLVED')

    def test_full_scoring_paths_reject_nonfinite_measurements_at_legal_tolerance(self):
        base_a = ROOT / 'tutorial/example_scoring'
        base_b = ROOT / 'tutorial/example_representation_scoring'
        truth = rows(ROOT / 'oracle/primitive_truth_tables/global_truth.tsv')
        namespace = rows(ROOT / 'benchmark/reference_tree/branch_namespace.tsv')
        certification = rows(ROOT / 'benchmark/representation_controls/representation_certification.tsv')
        for bad in ('inf', '-inf', 'nan'):
            with self.subTest(axis='a', value=bad):
                output = rows(base_a / 'pass_output.tsv')
                next(r for r in output if r['output_status'] == 'numeric')['output_value'] = bad
                scored = self.a.score_rows(truth, output, rows(base_a / 'pass_exposure.tsv'))
                self.assertEqual(sum(r['numeric_disposition'] == 'FAIL' for r in scored), 1)
            for side in ('baseline', 'equivalent'):
                with self.subTest(axis='b', side=side, value=bad):
                    baseline = rows(base_b / 'rep_pass_baseline.tsv')
                    equivalent = rows(base_b / 'rep_pass_equivalent.tsv')
                    target = baseline if side == 'baseline' else equivalent
                    next(r for r in target if r['output_status'] == 'numeric')['output_value'] = bad
                    scored = self.b.score_rows(namespace, baseline, equivalent, certification,
                                               rows(base_b / 'rep_pass_exposure.tsv'),
                                               'display_root_shift_true')
                    self.assertEqual(sum(r['numeric_disposition'] == 'FAIL' for r in scored), 1)


if __name__ == '__main__':
    unittest.main()
