#!/usr/bin/env python3
"""Build complete synthetic Axis-A PASS and conformance-FAIL submissions."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TRUTH = ROOT / "oracle" / "primitive_truth_tables" / "global_truth.tsv"
FIELDS = [
    "participant_id", "scenario_id", "step_id", "coordinate_id",
    "canonical_split_key", "output_layer", "output_state", "output_status",
    "output_value", "declared_coordinate_semantics",
]


def read_truth():
    with TRUTH.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def build(participant: str, fail_one_observed: bool):
    records = []
    failed = False
    for truth in read_truth():
        status = "numeric" if truth["state"] == "OBSERVED_PRIMITIVE" else "missing"
        value = truth["expected_value"]
        if fail_one_observed and not failed and truth["state"] == "OBSERVED_PRIMITIVE":
            status = "missing"
            value = "NA"
            failed = True
        records.append({
            "participant_id": participant,
            "scenario_id": truth["scenario_id"],
            "step_id": truth["step_id"],
            "coordinate_id": truth["coordinate_id"],
            "canonical_split_key": truth["canonical_split_key"],
            "output_layer": "primitive_axis",
            "output_state": "not_exposed",
            "output_status": status,
            "output_value": value,
            "declared_coordinate_semantics": "primitive_full_tree_edge",
        })
    return records


def write(path: Path, records):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def main() -> None:
    base = Path(__file__).resolve().parent
    write(base / "pass_output.tsv", build("synthetic_pass", False))
    write(base / "fail_output.tsv", build("synthetic_fail", True))


if __name__ == "__main__":
    main()
