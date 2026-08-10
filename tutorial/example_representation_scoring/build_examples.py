#!/usr/bin/env python3
"""Build method-neutral synthetic Axis-B representation-scoring fixtures."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
NAMESPACE = ROOT / "benchmark" / "reference_tree" / "branch_namespace.tsv"
FIELDS = [
    "participant_id", "scenario_id", "step_id", "coordinate_id",
    "canonical_split_key", "output_layer", "output_state", "output_status",
    "output_value", "declared_coordinate_semantics",
]


def namespace_rows():
    with NAMESPACE.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def build(participant, mutation=None, one_row=False):
    records = []
    rows = namespace_rows()[:1] if one_row else namespace_rows()
    for index, item in enumerate(rows):
        status = "numeric"
        value = item["branch_length"]
        if index == 0 and mutation == "availability":
            status = "missing"
            value = "NA"
        elif index == 0 and mutation == "numeric":
            value = f"{float(value) + 0.5:.15g}"
        records.append({
            "participant_id": participant,
            "scenario_id": "representation_control",
            "step_id": "display_root_comparison",
            "coordinate_id": item["coordinate_id"],
            "canonical_split_key": item["canonical_split_key"],
            "output_layer": "primitive_axis" if participant != "rep_not_exposed" else "native_path",
            "output_state": "not_exposed",
            "output_status": status,
            "output_value": value,
            "declared_coordinate_semantics": "primitive_full_tree_edge" if participant != "rep_not_exposed" else "endpoint_defined_native_path",
        })
    return records


def write(path, records):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def main():
    base = Path(__file__).resolve().parent
    for case, mutation in (("rep_pass", None), ("rep_fail_availability", "availability"), ("rep_fail_numeric", "numeric")):
        write(base / f"{case}_baseline.tsv", build(case))
        write(base / f"{case}_equivalent.tsv", build(case, mutation))
    write(base / "rep_not_exposed_baseline.tsv", build("rep_not_exposed", one_row=True))
    write(base / "rep_not_exposed_equivalent.tsv", build("rep_not_exposed", one_row=True))


if __name__ == "__main__":
    main()
