# Adapter contract

An adapter converts a native output into a method-neutral table. It must not repair, impute, reinterpret, or silently discard native values.

Required long-table columns:

```text
participant_id
scenario_id
step_id
coordinate_id
canonical_split_key
output_layer
output_state
output_status
output_value
declared_coordinate_semantics
```

Use literal `NA` for missing numeric values. Preserve zeros as numeric observations. `output_state` may be `OBSERVED_PRIMITIVE`, `NA_FUSE`, `NA_STRUCT`, reserved `NA_TOPO`, `not_exposed`, or `unresolved`; use `not_exposed` when a layer does not claim a state. Validate every coordinate crosswalk against canonical split keys.

Provide one exposure TSV row per output layer using the fields in `schemas/exposure.schema.json`. Claims are declared before scoring and are not inferred by the scorer.

For a fixed/shared primitive-axis claim, supply every expected canonical key. A coordinate that is unavailable is an explicit row with missing status; deleting the row is not a valid missingness representation. Duplicate, unknown, or inconsistent keys are rejected before scoring.

Real participant adapters remain private in the current anonymous release policy. The synthetic example demonstrates only the public interface.
