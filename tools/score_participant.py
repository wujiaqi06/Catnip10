#!/usr/bin/env python3
"""Exposure-aware, method-neutral Catnip10 Axis-A conformance scorer."""

from __future__ import annotations

import argparse
import csv
import math
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable


CELL_FIELDS = [
    "participant_id", "output_layer", "scenario_id", "step_id",
    "coordinate_id", "canonical_split_key", "oracle_coordinate_id",
    "oracle_state", "expected_value", "output_state", "output_status",
    "output_value", "adapter_validation_disposition", "identity_disposition",
    "state_disposition", "availability_disposition", "numeric_disposition",
    "disposition", "diagnostic_code",
]
SUMMARY_FIELDS = ["participant_id", "output_layer", "metric", "disposition", "count"]
OUTPUT_STATES = {"OBSERVED_PRIMITIVE", "NA_FUSE", "NA_STRUCT", "NA_TOPO", "not_exposed", "unresolved"}
OUTPUT_STATUSES = {"numeric", "present", "missing", "absent", "not_exposed", "unresolved"}


class SubmissionValidationError(ValueError):
    """The normalized adapter submission is not safe to score."""


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, fieldnames: list[str], records: Iterable[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def as_bool(value: str, field: str) -> bool:
    if value not in {"TRUE", "FALSE"}:
        raise SubmissionValidationError(f"{field} must be TRUE or FALSE, observed {value!r}")
    return value == "TRUE"


def load_truth(records: list[dict[str, str]]) -> dict[tuple[str, str, str], dict[str, str]]:
    index: dict[tuple[str, str, str], dict[str, str]] = {}
    for row in records:
        key = (row["scenario_id"], row["step_id"], row["canonical_split_key"])
        if key in index:
            raise SubmissionValidationError(f"Duplicate truth row: {key}")
        index[key] = row
    return index


def load_exposures(records: list[dict[str, str]]) -> dict[tuple[str, str], dict[str, object]]:
    index: dict[tuple[str, str], dict[str, object]] = {}
    for row in records:
        key = (row["participant_id"], row["output_layer"])
        if key in index:
            raise SubmissionValidationError(f"Duplicate exposure row: {key}")
        token = row.get("numeric_tolerance")
        message = (
            f"numeric_tolerance for {key} must be a finite, nonnegative number "
            f"encoded as text, observed {token!r}"
        )
        if not isinstance(token, str):
            raise SubmissionValidationError(message)
        try:
            declared = Decimal(token)
            tolerance = float(token)
        except (InvalidOperation, ValueError) as error:
            raise SubmissionValidationError(message) from error
        # Check the declaration's sign before binary64 rounding: a tiny
        # negative value must not evade validation by underflowing to -0.0.
        if not declared.is_finite() or declared < 0 or not math.isfinite(tolerance):
            raise SubmissionValidationError(message)
        parsed = {
            **row,
            "claims_primitive": as_bool(row["claims_primitive_axis_alignment"], "claims_primitive_axis_alignment"),
            "state": as_bool(row["exposes_primitive_state"], "exposes_primitive_state"),
            "availability": as_bool(row["exposes_primitive_availability"], "exposes_primitive_availability"),
            "numeric": as_bool(row["exposes_primitive_numeric"], "exposes_primitive_numeric"),
            "representation_identity": as_bool(row["exposes_representation_identity"], "exposes_representation_identity"),
            "representation_state": as_bool(row["exposes_representation_state"], "exposes_representation_state"),
            "representation_availability": as_bool(row["exposes_representation_availability"], "exposes_representation_availability"),
            "representation_numeric": as_bool(row["exposes_representation_numeric"], "exposes_representation_numeric"),
            "numeric_invariant": as_bool(row["expects_numeric_representation_invariance"], "expects_numeric_representation_invariance"),
            "tolerance": tolerance,
        }
        if not parsed["claims_primitive"] and any(parsed[name] for name in ("state", "availability", "numeric")):
            raise SubmissionValidationError(f"{key} exposes primitive checks while primitive alignment is FALSE")
        if not parsed["claims_primitive"] and any(
            parsed[name]
            for name in ("representation_identity", "representation_state", "representation_availability", "representation_numeric")
        ):
            raise SubmissionValidationError(f"{key} exposes representation checks without a shared primitive contract")
        if parsed["representation_numeric"] and not parsed["numeric_invariant"]:
            raise SubmissionValidationError(f"{key} exposes representation numeric scoring without declaring invariance")
        index[key] = parsed
    return index


def validate_submission(
    truth_records: list[dict[str, str]],
    output_records: list[dict[str, str]],
    exposure_records: list[dict[str, str]],
) -> tuple[dict[tuple[str, str, str], dict[str, str]], dict[tuple[str, str], dict[str, object]]]:
    """Validate adapter correctness and the complete Axis-A denominator."""

    truth_index = load_truth(truth_records)
    exposure_index = load_exposures(exposure_records)
    expected_keys = set(truth_index)
    submitted_by_group: dict[tuple[str, str], set[tuple[str, str, str]]] = defaultdict(set)
    seen: set[tuple[str, str, str, str, str]] = set()

    for row in output_records:
        group = (row["participant_id"], row["output_layer"])
        if group not in exposure_index:
            raise SubmissionValidationError(f"Missing exposure declaration for output group {group}")
        key = (row["scenario_id"], row["step_id"], row["canonical_split_key"])
        unique = (*group, *key)
        if unique in seen:
            raise SubmissionValidationError(f"Duplicate normalized output key: {unique}")
        seen.add(unique)
        if key not in truth_index:
            raise SubmissionValidationError(f"Unknown canonical benchmark key: {key}")
        truth = truth_index[key]
        if row["coordinate_id"] != truth["coordinate_id"]:
            raise SubmissionValidationError(
                f"Coordinate/canonical-split crosswalk mismatch for {unique}: "
                f"submitted={row['coordinate_id']} expected={truth['coordinate_id']}"
            )
        exposure = exposure_index[group]
        if row["declared_coordinate_semantics"] != exposure["declared_coordinate_semantics"]:
            raise SubmissionValidationError(f"Output semantics differ from exposure declaration for {group}")
        if row["output_state"] not in OUTPUT_STATES:
            raise SubmissionValidationError(f"Invalid output_state for {unique}: {row['output_state']!r}")
        if row["output_status"] not in OUTPUT_STATUSES:
            raise SubmissionValidationError(f"Invalid output_status for {unique}: {row['output_status']!r}")
        submitted_by_group[group].add(key)

    for group, exposure in exposure_index.items():
        if not exposure["claims_primitive"]:
            continue
        submitted = submitted_by_group.get(group, set())
        missing = expected_keys - submitted
        extra = submitted - expected_keys
        if missing or extra:
            raise SubmissionValidationError(
                f"Incomplete fixed/shared-axis submission for {group}: "
                f"expected={len(expected_keys)} observed={len(submitted)} "
                f"missing={len(missing)} extra={len(extra)}"
            )
    return truth_index, exposure_index


def score_state(row: dict[str, str], truth: dict[str, str], exposed: bool) -> str:
    if not exposed:
        return "NOT-EXPOSED"
    observed = row["output_state"]
    if observed == "unresolved":
        return "UNRESOLVED"
    if observed == "not_exposed":
        return "FAIL"
    return "PASS" if observed == truth["state"] else "FAIL"


def score_availability(row: dict[str, str], truth: dict[str, str], exposed: bool) -> str:
    if not exposed:
        return "NOT-EXPOSED"
    status = row["output_status"]
    if status == "unresolved":
        return "UNRESOLVED"
    if status == "not_exposed":
        return "FAIL"
    expected_available = truth["state"] == "OBSERVED_PRIMITIVE"
    observed_available = status in {"numeric", "present"}
    return "PASS" if observed_available == expected_available else "FAIL"


def score_numeric(row: dict[str, str], truth: dict[str, str], exposed: bool, tolerance: float) -> str:
    if not exposed:
        return "NOT-EXPOSED"
    # Public entry points validate exposure first; keep this comparison safe
    # when called directly as well. Inf <= Inf must never certify a number.
    if not math.isfinite(tolerance) or tolerance < 0:
        return "FAIL"
    status = row["output_status"]
    if status == "unresolved":
        return "UNRESOLVED"
    if status == "not_exposed":
        return "FAIL"
    if truth["state"] != "OBSERVED_PRIMITIVE":
        return "FAIL" if status in {"numeric", "present"} else "PASS"
    if status != "numeric":
        return "FAIL"
    try:
        observed = float(row["output_value"])
        expected = float(truth["expected_value"])
    except ValueError:
        return "FAIL"
    if not math.isfinite(observed) or not math.isfinite(expected):
        return "FAIL"
    return "PASS" if abs(observed - expected) <= tolerance else "FAIL"


def combine(identity: str, checks: list[str]) -> str:
    dispositions = [identity, *checks]
    if "FAIL" in dispositions:
        return "FAIL"
    if "UNRESOLVED" in dispositions:
        return "UNRESOLVED"
    if "PASS" in dispositions:
        return "PASS"
    return "NOT-EXPOSED"


def diagnostic(truth: dict[str, str], row: dict[str, str], checks: dict[str, str], overall: str) -> str:
    if overall == "NOT-EXPOSED":
        return "primitive_contract_not_exposed"
    if overall == "UNRESOLVED":
        return "insufficient_public_evidence"
    if overall == "PASS":
        return "exposed_checks_match"
    if checks["availability"] == "FAIL":
        return "expected_available_missing" if truth["state"] == "OBSERVED_PRIMITIVE" else "expected_ineligible_present"
    if checks["numeric"] == "FAIL":
        if truth["state"] != "OBSERVED_PRIMITIVE":
            return "expected_ineligible_numeric"
        if row["output_status"] != "numeric":
            return "expected_numeric_missing"
        return "numeric_mismatch"
    if checks["state"] == "FAIL":
        return "coordinate_state_mismatch"
    return "declared_check_failed"


def score_rows(
    truth_records: list[dict[str, str]],
    output_records: list[dict[str, str]],
    exposure_records: list[dict[str, str]],
) -> list[dict[str, str]]:
    truth_index, exposure_index = validate_submission(truth_records, output_records, exposure_records)
    scored: list[dict[str, str]] = []
    for row in output_records:
        key = (row["scenario_id"], row["step_id"], row["canonical_split_key"])
        truth = truth_index[key]
        exposure = exposure_index[(row["participant_id"], row["output_layer"])]
        identity = "PASS" if exposure["claims_primitive"] else "NOT-EXPOSED"
        checks = {
            "state": score_state(row, truth, bool(exposure["state"])),
            "availability": score_availability(row, truth, bool(exposure["availability"])),
            "numeric": score_numeric(row, truth, bool(exposure["numeric"]), float(exposure["tolerance"])),
        }
        overall = combine(identity, list(checks.values()))
        scored.append({
            "participant_id": row["participant_id"],
            "output_layer": row["output_layer"],
            "scenario_id": row["scenario_id"],
            "step_id": row["step_id"],
            "coordinate_id": row["coordinate_id"],
            "canonical_split_key": row["canonical_split_key"],
            "oracle_coordinate_id": truth["coordinate_id"],
            "oracle_state": truth["state"],
            "expected_value": truth["expected_value"],
            "output_state": row["output_state"],
            "output_status": row["output_status"],
            "output_value": row["output_value"],
            "adapter_validation_disposition": "PASS",
            "identity_disposition": identity,
            "state_disposition": checks["state"],
            "availability_disposition": checks["availability"],
            "numeric_disposition": checks["numeric"],
            "disposition": overall,
            "diagnostic_code": diagnostic(truth, row, checks, overall),
        })
    return scored


def summarize(scored: list[dict[str, str]]) -> list[dict[str, object]]:
    counts: Counter[tuple[str, str, str, str]] = Counter()
    metrics = {
        "adapter_validation": "adapter_validation_disposition",
        "identity": "identity_disposition",
        "state": "state_disposition",
        "availability": "availability_disposition",
        "numeric": "numeric_disposition",
        "overall": "disposition",
    }
    for row in scored:
        for metric, field in metrics.items():
            counts[(row["participant_id"], row["output_layer"], metric, row[field])] += 1
    return [
        {"participant_id": participant, "output_layer": layer, "metric": metric, "disposition": disposition, "count": count}
        for (participant, layer, metric, disposition), count in sorted(counts.items())
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--truth", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--exposure", required=True, type=Path)
    parser.add_argument("--cell-output", required=True, type=Path)
    parser.add_argument("--summary-output", required=True, type=Path)
    args = parser.parse_args()
    try:
        scored = score_rows(read_tsv(args.truth), read_tsv(args.input), read_tsv(args.exposure))
    except SubmissionValidationError as error:
        parser.error(str(error))
    write_tsv(args.cell_output, CELL_FIELDS, scored)
    write_tsv(args.summary_output, SUMMARY_FIELDS, summarize(scored))


if __name__ == "__main__":
    main()
