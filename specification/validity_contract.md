# Validity contract

Catnip10 defines two normative validity axes. Neither axis is replaced by numerical plausibility, successful execution, or downstream model fit.

## Fixed reference axis

The reference axis contains 17 primitive edges from the frozen 10-tip tree. Human-readable aliases `B1` through `B17` are stable only within this benchmark. The normative identity of each primitive edge is its canonical unrooted split key in `benchmark/reference_tree/branch_namespace.tsv`.

## Axis A: pruning-aware coordinate eligibility

For each scenario, pruning step, and primitive coordinate, the oracle assigns exactly one state:

- `observed`: the primitive edge remains independently evaluable.
- `NA_fuse`: the primitive edge contributes to a valid contracted composite edge but is not independently evaluable.
- `NA_struct`: the primitive edge is absent from the retained graph and is not represented by a surviving composite edge.

A numerical value can be valid for a reduced-tree path or endpoint-defined native object while remaining ineligible as the value of an original primitive coordinate.

## Axis B: representation-stable coordinate identity and availability

Coordinate identity is established by the canonical unrooted split key, not by edge order, internal-node number, child rotation, Newick byte order, or an arbitrary serialization point. Equivalent weighted unrooted representations must yield the same canonical split set and aligned branch lengths.

Availability is interpreted only under its declared semantics. A native endpoint or path can remain available even when no independently eligible primitive coordinate is exposed. Conversely, a primitive coordinate can be eligible only when the pruning truth table marks it `observed`.

## Orthogonal controls and supporting diagnostics

Native numerical or path correctness is an orthogonal control. It is scored only when an independently checkable native expectation is supplied and the participant declares that exposure. It cannot establish primitive-coordinate eligibility by itself.

Downstream discrepancy tracing is supporting diagnostic evidence. It can locate propagation from a scored interface into later matrices but is not a third validity axis.

## Precision

Expected branch lengths are stored at source precision. Exact checks use a default absolute tolerance of `1e-9`; a participant may declare a wider tolerance only before scoring and with a numerical justification.
