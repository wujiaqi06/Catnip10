#!/usr/bin/env python3
"""Rebuild public long tables and ledgers from frozen anonymous matrices."""

from __future__ import annotations

import csv
import importlib.util
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCORING_MODULE_PATH = ROOT / "tools" / "score_participant.py"
spec = importlib.util.spec_from_file_location("catnip10_axis_a", SCORING_MODULE_PATH)
scorer = importlib.util.module_from_spec(spec)
assert spec.loader is not None
sys.modules[spec.name] = scorer
spec.loader.exec_module(scorer)


LONG_FIELDS = [
    "participant_id", "scenario_id", "step_id", "coordinate_id",
    "canonical_split_key", "output_layer", "output_state", "output_status",
    "output_value", "declared_coordinate_semantics",
]


def matrix_rows(path: Path, participant: str, layer: str, semantics: str, availability: bool = False):
    namespace = {
        row["coordinate_id"]: row["canonical_split_key"]
        for row in scorer.read_tsv(ROOT / "benchmark" / "reference_tree" / "branch_namespace.tsv")
    }
    for wide in scorer.read_tsv(path):
        for index in range(1, 18):
            coordinate = f"B{index}"
            value = wide[coordinate]
            if availability:
                status = "present" if value == "numeric" else "missing"
                output_value = "NA"
            else:
                status = "missing" if value == "NA" else "numeric"
                output_value = value
            yield {
                "participant_id": participant,
                "scenario_id": wide["scenario_id"],
                "step_id": wide["step_id"],
                "coordinate_id": coordinate,
                "canonical_split_key": namespace[coordinate],
                "output_layer": layer,
                "output_state": "not_exposed",
                "output_status": status,
                "output_value": output_value,
                "declared_coordinate_semantics": semantics,
            }


def rebuild(participant: str, sources: list[tuple[str, str, str, bool]]) -> None:
    base = ROOT / "participants" / participant
    records = []
    for filename, layer, semantics, availability in sources:
        records.extend(matrix_rows(base / "normalized_outputs" / filename, participant, layer, semantics, availability))
    long_path = base / "normalized_outputs" / "participant_output_long.tsv"
    scorer.write_tsv(long_path, LONG_FIELDS, records)
    truth = scorer.read_tsv(ROOT / "oracle" / "primitive_truth_tables" / "global_truth.tsv")
    truth += scorer.read_tsv(ROOT / "oracle" / "primitive_truth_tables" / "local_truth.tsv")
    exposure = scorer.read_tsv(base / "exposure_profile.tsv")
    scored = scorer.score_rows(truth, records, exposure)
    scorer.write_tsv(base / "audit_cells.tsv", scorer.CELL_FIELDS, scored)
    scorer.write_tsv(base / "audit_summary.tsv", scorer.SUMMARY_FIELDS, scorer.summarize(scored))


def main() -> None:
    rebuild("method_A", [
        ("global_primitive_axis_matrix.tsv", "primitive_axis", "primitive_full_tree_edge", False),
        ("local_primitive_axis_matrix.tsv", "primitive_axis", "primitive_full_tree_edge", False),
    ])
    rebuild("method_B", [
        ("global_native_distance_matrix.tsv", "native_distance", "endpoint_defined_native_distance", False),
        ("local_native_distance_matrix.tsv", "native_distance", "endpoint_defined_native_distance", False),
        ("global_availability_matrix.tsv", "availability", "native_object_availability", True),
        ("local_availability_matrix.tsv", "availability", "native_object_availability", True),
    ])


if __name__ == "__main__":
    main()
