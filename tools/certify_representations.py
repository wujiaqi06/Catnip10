#!/usr/bin/env python3
"""Independently certify Catnip10 equivalent-representation fixtures."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import sys
from pathlib import Path


FIELDS = [
    "representation_id", "baseline_representation_id", "serialization_changed",
    "child_order_changed", "actual_display_root_shift", "tips_equivalent",
    "splits_equivalent", "split_lengths_equivalent", "strict_equivalence",
    "newick_file",
]


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def load_split_module(root: Path):
    path = root / "oracle" / "graph_contraction" / "canonical_splits.py"
    spec = importlib.util.spec_from_file_location("catnip10_representation_splits", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def certify(root: Path, manifest_path: Path) -> list[dict[str, str]]:
    module = load_split_module(root)
    manifest = read_tsv(manifest_path)
    baseline_row = next(row for row in manifest if row["representation_id"] == "baseline")
    controls = manifest_path.parent
    baseline_path = controls / baseline_row["newick_file"]
    records = []
    for row in manifest:
        observed_path = controls / row["newick_file"]
        computed = module.certify_representation(baseline_path, observed_path)
        for field, value in computed.items():
            expected = "TRUE" if value else "FALSE"
            if row[field] != expected:
                raise ValueError(
                    f"Manifest mismatch for {row['representation_id']}:{field}; "
                    f"recorded={row[field]} computed={expected}"
                )
        strict = computed["tips_equivalent"] and computed["splits_equivalent"] and computed["split_lengths_equivalent"]
        records.append({
            "representation_id": row["representation_id"],
            "baseline_representation_id": "baseline",
            **{field: "TRUE" if value else "FALSE" for field, value in computed.items()},
            "strict_equivalence": "TRUE" if strict else "FALSE",
            "newick_file": row["newick_file"],
        })
    return records


def write_tsv(path: Path, records: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        records = certify(root, args.manifest)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    write_tsv(args.output, records)


if __name__ == "__main__":
    main()
