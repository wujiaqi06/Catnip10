# Scoring rules

Scoring is conditional on the machine-readable exposure declaration. Canonical split identity is resolved before any state, availability, or numeric comparison.

## Adapter/input validation

- A row is aligned by `(scenario_id, step_id, canonical_split_key)`.
- `coordinate_id` is checked against the oracle coordinate associated with that split; it is never used as a substitute for canonical identity.
- For an exposed fixed/shared primitive layer, the submitted key set must exactly equal the expected benchmark key set.
- Missing rows, duplicate keys, unknown keys, or split/ID mismatches are hard adapter-validation errors before conformance scoring. The denominator is never silently reduced.
- Adapter-validation `PASS` establishes only that the normalized input is scoreable. It does not award the participant identity `PASS` for a contract the workflow does not claim.

## State check

State scoring compares `output_state` with `OBSERVED_PRIMITIVE`, `NA_FUSE`, `NA_STRUCT`, or reserved `NA_TOPO` only when `exposes_primitive_state=TRUE`. A layer that collapses distinct ineligible states to generic missingness must declare this check unexposed.

## Availability check

When `exposes_primitive_availability=TRUE`, `numeric` or `present` means available and `missing` or `absent` means unavailable. Oracle `OBSERVED_PRIMITIVE` is the only primitive-available state. Native-object availability is not silently reinterpreted as primitive-coordinate availability.

## Numeric check

When `exposes_primitive_numeric=TRUE`:

- expected `OBSERVED_PRIMITIVE` plus a numeric match within tolerance is `PASS`;
- expected `OBSERVED_PRIMITIVE` plus missing, nonnumeric, or displaced output is `FAIL`;
- expected `NA_FUSE`, `NA_STRUCT`, or reserved `NA_TOPO` plus missing output is `PASS`;
- an ineligible state plus a numeric primitive claim is `FAIL`.

Native numerical/path correctness is a separate optional control and requires an independent native expectation. It is not inferred from a primitive truth value that happens to be numerically equal.

## Axis-B representation scoring

Axis B is scored only after the two input tree representations independently certify identical tips, canonical split sets, and split-specific branch lengths. Strict-equivalence failure makes the test precondition unavailable and stops scoring.

For a true display-root challenge, baseline and equivalent-representation outputs are aligned by canonical split identity. Participant identity, state, availability, and declared invariant numeric values are compared separately. Raw columns and serialized edge positions are never compared.

Numeric representation scoring applies only to retained numeric values. If both representations are unavailable at a coordinate, availability may conform, but numeric equality is `NOT-EXPOSED`; if availability differs, numeric comparison is `UNRESOLVED` and the availability check determines conformance.

A serialization-only no-op with `actual_display_root_shift=FALSE` remains a regression control and is rejected as the true display-root challenge.

## Cell disposition

Exposed conformance checks are combined in this priority order: any `FAIL` gives `FAIL`; otherwise any `UNRESOLVED` gives `UNRESOLVED`; otherwise any `PASS` gives `PASS`; if no normative check is exposed, the cell is `NOT-EXPOSED`.

## Aggregation

Cell results are retained. Aggregate counts are descriptive summaries of this frozen benchmark and do not establish prevalence across datasets, versions, or implementations.
