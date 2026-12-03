# Exposure contract

A participant must declare the semantics of every exposed output layer before scoring.

Required declaration fields:

- `participant_id`
- `interface_class`
- `input_tree_semantics`
- `output_coordinate_semantics`
- `missingness_semantics`
- `claims_primitive_axis_alignment`
- `numeric_tolerance`
- `normalized_output_files`

Each normalized output layer additionally declares, as `TRUE` or `FALSE`:

- `exposes_primitive_state`
- `exposes_primitive_availability`
- `exposes_primitive_numeric`
- `exposes_representation_identity`
- `exposes_representation_state`
- `exposes_representation_availability`
- `exposes_representation_numeric`
- `expects_numeric_representation_invariance`

These flags are normative scoring inputs. A native endpoint/path layer normally declares all primitive and representation fields as `FALSE` unless it separately exposes and claims a fixed/shared primitive-axis projection. Representation numeric scoring additionally requires a prior declaration that the numerical object is invariant under certified equivalent representations.

`numeric_tolerance` is a finite, nonnegative absolute tolerance written as text,
for example `0` (exact numeric equality) or `1e-9`. Both scoring axes reject
negative values, `Inf`/`Infinity`, `NaN`, and values that overflow to infinity
before scoring, even when a layer does not expose numeric checks. Invalid
declarations are submission errors, not numeric conformance results.

An exposed numeric comparison can pass only when both compared values are
finite. Nonfinite measured or expected values produce numeric `FAIL`; they
are not converted to zero or treated as missing observations. The low-level
numeric comparison functions also reject invalid tolerances with `FAIL` if
called directly, bypassing the exposure-validation entry point. Exposure,
availability, and unresolved-value rules otherwise retain their meanings.

The public interface accepts TSV matrices or long tables keyed by scenario, step, and `coordinate_id`. A participant may expose a fixed-index primitive layer, an endpoint-defined native layer, an availability layer, or multiple clearly separated layers.

For Axis A, a layer with `claims_primitive_axis_alignment=TRUE` must submit the complete expected `(scenario, step, canonical split)` key set. Unavailable coordinates remain explicit rows with declared missingness; absent, duplicate, unknown, or inconsistent keys are input errors before conformance scoring.

Package-specific adapters and internal object names are outside the public interface. The normalized table plus its exposure row is the audit boundary. The public scorer does not infer a stronger claim from a participant's name, output shape, or numerical resemblance to the oracle.
