#!/usr/bin/env python3
"""Method-neutral Catnip10 Axis-B representation-stability scorer."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import math
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path


CELL_FIELDS = [
    "participant_id", "output_layer", "representation_id", "coordinate_id",
    "canonical_split_key", "baseline_output_state", "equivalent_output_state",
    "baseline_output_status", "equivalent_output_status", "baseline_output_value",
    "equivalent_output_value", "adapter_validation_disposition",
    "identity_disposition", "state_disposition", "availability_disposition",
    "numeric_disposition", "disposition", "diagnostic_code",
]
SUMMARY_FIELDS = ["participant_id", "output_layer", "metric", "disposition", "count"]


@lru_cache(maxsize=1)
def load_axis_a_module(root: Path):
    # main() and score_rows() must share the same validation exception class.
    # Reloading the module creates a new class that bypasses the CLI handler.
    path = root / "tools" / "score_participant.py"
    spec = importlib.util.spec_from_file_location("catnip10_axis_a", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def load_certification(records, representation_id: str, error_type):
    matches = [row for row in records if row["representation_id"] == representation_id]
    if len(matches) != 1:
        raise error_type(f"Expected one certification row for {representation_id!r}, observed {len(matches)}")
    record = matches[0]
    if record["strict_equivalence"] != "TRUE":
        raise error_type(f"Representation {representation_id!r} failed strict-equivalence precondition")
    if record["actual_display_root_shift"] != "TRUE":
        raise error_type(f"Representation {representation_id!r} is not a true display-root-shift challenge")
    return record


def validate_one(label, records, namespace, exposures, error_type):
    indexed = {}
    by_group = defaultdict(set)
    for row in records:
        group = (row["participant_id"], row["output_layer"])
        if group not in exposures:
            raise error_type(f"Missing exposure declaration for {label} group {group}")
        split = row["canonical_split_key"]
        unique = (*group, split)
        if unique in indexed:
            raise error_type(f"Duplicate {label} representation key: {unique}")
        if split not in namespace:
            raise error_type(f"Unknown {label} canonical split key: {split}")
        if row["coordinate_id"] != namespace[split]["coordinate_id"]:
            raise error_type(f"Coordinate/canonical-split crosswalk mismatch in {label}: {unique}")
        exposure = exposures[group]
        if row["declared_coordinate_semantics"] != exposure["declared_coordinate_semantics"]:
            raise error_type(f"Output semantics differ from exposure declaration for {label} group {group}")
        if row["output_state"] not in {"OBSERVED_PRIMITIVE", "NA_FUSE", "NA_STRUCT", "NA_TOPO", "not_exposed", "unresolved"}:
            raise error_type(f"Invalid {label} output_state for {unique}")
        if row["output_status"] not in {"numeric", "present", "missing", "absent", "not_exposed", "unresolved"}:
            raise error_type(f"Invalid {label} output_status for {unique}")
        indexed[unique] = row
        by_group[group].add(split)
    expected = set(namespace)
    for group, exposure in exposures.items():
        if not exposure["claims_primitive"]:
            continue
        observed = by_group.get(group, set())
        if observed != expected:
            raise error_type(
                f"Incomplete {label} shared-axis representation for {group}: "
                f"expected={len(expected)} observed={len(observed)}"
            )
    return indexed, by_group


def available(status: str) -> bool:
    return status in {"numeric", "present"}


def score_state(baseline, equivalent, exposed):
    if not exposed:
        return "NOT-EXPOSED"
    values = {baseline["output_state"], equivalent["output_state"]}
    if "unresolved" in values:
        return "UNRESOLVED"
    if "not_exposed" in values:
        return "FAIL"
    return "PASS" if baseline["output_state"] == equivalent["output_state"] else "FAIL"


def score_availability(baseline, equivalent, exposed):
    if not exposed:
        return "NOT-EXPOSED"
    values = {baseline["output_status"], equivalent["output_status"]}
    if "unresolved" in values:
        return "UNRESOLVED"
    if "not_exposed" in values:
        return "FAIL"
    return "PASS" if available(baseline["output_status"]) == available(equivalent["output_status"]) else "FAIL"


def score_numeric(baseline, equivalent, exposed, invariant, tolerance):
    if not exposed or not invariant:
        return "NOT-EXPOSED"
    if not math.isfinite(tolerance) or tolerance < 0:
        return "FAIL"
    left_available = available(baseline["output_status"])
    right_available = available(equivalent["output_status"])
    if left_available != right_available:
        return "UNRESOLVED"
    if not left_available:
        return "NOT-EXPOSED"
    if baseline["output_status"] != "numeric" or equivalent["output_status"] != "numeric":
        return "UNRESOLVED"
    try:
        left = float(baseline["output_value"])
        right = float(equivalent["output_value"])
    except ValueError:
        return "UNRESOLVED"
    if not math.isfinite(left) or not math.isfinite(right):
        return "FAIL"
    return "PASS" if abs(left - right) <= tolerance else "FAIL"


def diagnostic(overall, checks):
    if overall == "NOT-EXPOSED":
        return "representation_contract_not_exposed"
    if overall == "UNRESOLVED":
        return "representation_evidence_unresolved"
    if overall == "PASS":
        return "representation_checks_match"
    if checks["availability"] == "FAIL":
        return "representation_availability_changed"
    if checks["numeric"] == "FAIL":
        return "representation_numeric_changed"
    if checks["state"] == "FAIL":
        return "representation_state_changed"
    return "representation_identity_changed"


def score_rows(namespace_records, baseline_records, equivalent_records, certification_records, exposure_records, representation_id):
    root = Path(__file__).resolve().parents[1]
    axis_a = load_axis_a_module(root)
    certification = load_certification(certification_records, representation_id, axis_a.SubmissionValidationError)
    namespace = {row["canonical_split_key"]: row for row in namespace_records}
    if len(namespace) != len(namespace_records):
        raise axis_a.SubmissionValidationError("Duplicate canonical split in branch namespace")
    exposures = axis_a.load_exposures(exposure_records)
    baseline_index, baseline_groups = validate_one(
        "baseline", baseline_records, namespace, exposures, axis_a.SubmissionValidationError
    )
    equivalent_index, equivalent_groups = validate_one(
        "equivalent", equivalent_records, namespace, exposures, axis_a.SubmissionValidationError
    )
    scored = []
    for group, exposure in exposures.items():
        keys = baseline_groups.get(group, set()) | equivalent_groups.get(group, set())
        for split in sorted(keys):
            unique = (*group, split)
            if unique not in baseline_index or unique not in equivalent_index:
                raise axis_a.SubmissionValidationError(f"Representation pair has an absent normalized row: {unique}")
            baseline = baseline_index[unique]
            equivalent = equivalent_index[unique]
            identity = "PASS" if exposure["representation_identity"] else "NOT-EXPOSED"
            checks = {
                "state": score_state(baseline, equivalent, bool(exposure["representation_state"])),
                "availability": score_availability(baseline, equivalent, bool(exposure["representation_availability"])),
                "numeric": score_numeric(
                    baseline, equivalent, bool(exposure["representation_numeric"]),
                    bool(exposure["numeric_invariant"]), float(exposure["tolerance"]),
                ),
            }
            overall = axis_a.combine(identity, list(checks.values()))
            scored.append({
                "participant_id": group[0],
                "output_layer": group[1],
                "representation_id": certification["representation_id"],
                "coordinate_id": namespace[split]["coordinate_id"],
                "canonical_split_key": split,
                "baseline_output_state": baseline["output_state"],
                "equivalent_output_state": equivalent["output_state"],
                "baseline_output_status": baseline["output_status"],
                "equivalent_output_status": equivalent["output_status"],
                "baseline_output_value": baseline["output_value"],
                "equivalent_output_value": equivalent["output_value"],
                "adapter_validation_disposition": "PASS",
                "identity_disposition": identity,
                "state_disposition": checks["state"],
                "availability_disposition": checks["availability"],
                "numeric_disposition": checks["numeric"],
                "disposition": overall,
                "diagnostic_code": diagnostic(overall, checks),
            })
    return scored


def summarize(scored):
    metrics = {
        "adapter_validation": "adapter_validation_disposition",
        "identity": "identity_disposition",
        "state": "state_disposition",
        "availability": "availability_disposition",
        "numeric": "numeric_disposition",
        "overall": "disposition",
    }
    counts = Counter()
    for row in scored:
        for metric, field in metrics.items():
            counts[(row["participant_id"], row["output_layer"], metric, row[field])] += 1
    return [
        {"participant_id": participant, "output_layer": layer, "metric": metric, "disposition": disposition, "count": count}
        for (participant, layer, metric, disposition), count in sorted(counts.items())
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--namespace", required=True, type=Path)
    parser.add_argument("--baseline-output", required=True, type=Path)
    parser.add_argument("--equivalent-output", required=True, type=Path)
    parser.add_argument("--certification", required=True, type=Path)
    parser.add_argument("--representation-id", required=True)
    parser.add_argument("--exposure", required=True, type=Path)
    parser.add_argument("--cell-output", required=True, type=Path)
    parser.add_argument("--summary-output", required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    axis_a = load_axis_a_module(root)
    try:
        scored = score_rows(
            axis_a.read_tsv(args.namespace),
            axis_a.read_tsv(args.baseline_output),
            axis_a.read_tsv(args.equivalent_output),
            axis_a.read_tsv(args.certification),
            axis_a.read_tsv(args.exposure),
            args.representation_id,
        )
    except axis_a.SubmissionValidationError as error:
        parser.error(str(error))
    axis_a.write_tsv(args.cell_output, CELL_FIELDS, scored)
    axis_a.write_tsv(args.summary_output, SUMMARY_FIELDS, summarize(scored))


if __name__ == "__main__":
    main()
