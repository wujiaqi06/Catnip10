# Coordinate states

| State | Primitive-coordinate meaning | Expected primitive value |
|---|---|---|
| `observed` | The original primitive edge remains independently evaluable. | Numeric |
| `NA_fuse` | The primitive edge survives only as a member of a contracted composite. | `NA` |
| `NA_struct` | The primitive edge is structurally absent from the retained graph. | `NA` |

Composite ledgers are separate from primitive truth tables. A composite can be a valid reduced-tree object even when every constituent primitive cell is ineligible for a standalone value.

Missingness codes describe coordinate state, not software failure. A failure disposition requires comparison between the declared exposure claim and the expected state.
