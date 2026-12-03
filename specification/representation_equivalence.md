# Representation-equivalence contract

Representation controls test whether two serialized trees describe the same weighted unrooted split set.

Both trees must have nonempty, unique terminal labels before their tips or splits
are converted to sets. A repeated label is an invalid tree input, even when its
branch length matches an existing edge; it cannot certify strict equivalence or
a display-root shift. Certification rejects an invalid baseline or control
before writing the output table.

For every control, compute independently:

1. identical tip sets;
2. identical canonical split keys;
3. identical branch lengths after canonical alignment;
4. whether the serialized Newick changed;
5. whether child order changed;
6. whether the display-root location actually changed.

A changed Newick string is not sufficient evidence that the intended representation variable changed. Catnip10 defines the display-root signature as the unordered partition of tip sets incident to the serialized root vertex. A true shift requires that signature to change; child reordering around the same vertex does not qualify.

The machine-readable manifest records requested transformations and certified outcomes. Tests recompute those outcomes from the Newick files and compare them with the manifest rather than trusting manifest booleans as evidence.

## Display convention

Display root is the root location used to serialize or traverse a tree representation. It is not part of authoritative unrooted branch identity.

Catnip10 intentionally displays the baseline benchmark from the `t10`/outgroup side. In public artwork this location is labeled `t10 = DISPLAY ROOT`. The label fixes a display orientation, not a biological or evolutionary root, and coordinate identity remains the canonical unrooted split key.

`display_root_shift_true.nwk` moves the serialization root while preserving the exact weighted unrooted split object. `display_root_shift_request_noop.nwk` changes serialization without moving the display root and is retained as a negative regression control. Axis-B participant scoring requires the independently computed certification record.
