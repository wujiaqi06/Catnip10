#!/usr/bin/env python3
"""Convert a synthetic wide B1..B17 table to the public long interface."""

import csv
import sys


def main(source: str, namespace_source: str, destination: str) -> None:
    with open(source, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    with open(namespace_source, newline="", encoding="utf-8") as handle:
        namespace = {
            row["coordinate_id"]: row["canonical_split_key"]
            for row in csv.DictReader(handle, delimiter="\t")
        }
    fields = [
        "participant_id", "scenario_id", "step_id", "coordinate_id",
        "canonical_split_key", "output_layer", "output_state", "output_status", "output_value",
        "declared_coordinate_semantics",
    ]
    with open(destination, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            for index in range(1, 18):
                coordinate = f"B{index}"
                value = row[coordinate]
                writer.writerow({
                    "participant_id": "synthetic_example",
                    "scenario_id": row["scenario_id"],
                    "step_id": row["step_id"],
                    "coordinate_id": coordinate,
                    "canonical_split_key": namespace[coordinate],
                    "output_layer": "primitive_axis",
                    "output_state": "not_exposed",
                    "output_status": "missing" if value == "NA" else "numeric",
                    "output_value": value,
                    "declared_coordinate_semantics": "primitive_full_tree_edge",
                })


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("Usage: synthetic_adapter.py INPUT.tsv BRANCH_NAMESPACE.tsv OUTPUT.tsv")
    main(sys.argv[1], sys.argv[2], sys.argv[3])
