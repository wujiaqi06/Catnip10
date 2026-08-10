# Method B exposure declaration

| Field | Declaration |
|---|---|
| `participant_id` | `method_B` |
| `interface_class` | endpoint-defined native-distance workflow |
| `input_tree_semantics` | weighted unrooted gene trees |
| `output_coordinate_semantics` | endpoint-associated native distances plus an availability layer |
| `missingness_semantics` | layer-specific; see normalized status matrices |
| `claims_primitive_axis_alignment` | no for native distances unless explicitly projected and declared |
| `exposes_primitive_state` | no |
| `exposes_primitive_availability` | no; the public flag describes native-object availability |
| `exposes_primitive_numeric` | no; the values have endpoint/path semantics |
| `exposes_representation_identity` | no |
| `exposes_representation_state` | no |
| `exposes_representation_availability` | no |
| `exposes_representation_numeric` | no |
| `numeric_tolerance` | `1e-9` for independently checkable native distances |

The machine-readable declaration is `exposure_profile.tsv`. Consequently, primitive-axis dispositions for these layers are `NOT-EXPOSED`, not failures. The public files are normalized exports only. The true adapter, source version, commands, patches, and logs are sealed privately.
