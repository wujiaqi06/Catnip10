# Method A exposure declaration

| Field | Declaration |
|---|---|
| `participant_id` | `method_A` |
| `interface_class` | fixed-index branch-path workflow |
| `input_tree_semantics` | weighted unrooted gene trees aligned to a declared full-tree axis |
| `output_coordinate_semantics` | normalized single-edge values on the declared primitive axis |
| `missingness_semantics` | unavailable primitive cell represented as `NA` |
| `claims_primitive_axis_alignment` | yes for the normalized primitive-axis layer |
| `exposes_primitive_state` | no; generic missingness does not distinguish `NA_fuse` from `NA_struct` |
| `exposes_primitive_availability` | yes |
| `exposes_primitive_numeric` | yes |
| `exposes_representation_identity` | yes |
| `exposes_representation_state` | no; generic missingness does not distinguish coordinate states |
| `exposes_representation_availability` | yes |
| `exposes_representation_numeric` | yes; normalized primitive values are declared representation-invariant |
| `numeric_tolerance` | `1e-9` |

The machine-readable declaration is `exposure_profile.tsv`. The public files are normalized exports only. The true adapter, source version, commands, patches, and logs are sealed privately.
