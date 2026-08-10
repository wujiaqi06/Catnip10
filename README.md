# Catnip10

Catnip10 is a deterministic 10-tip conformance benchmark for branch-coordinate workflows under taxon pruning and equivalent tree representations.

Small enough to trace completely. Structured enough to test every declared coordinate claim.

**Interactive tutorial:** [Catnip10 web guide](https://wujiaqi06.github.io/catnip10/)

> **We may be small, but we see all.**

<p align="center">
  <img src="assets/catnip10_mascot.jpg"
       alt="Catnip10 mascot: the 10-tip audit tree with t10 marked as DISPLAY ROOT"
       width="520">
</p>

<p align="center"><em>Project mascot; authoritative benchmark trees and truth tables are provided separately as machine-readable assets.</em></p>

## What it tests

Catnip10 freezes a full-tree primitive branch axis, two controlled pruning schedules, graph-derived expected states, composite provenance ledgers, and representation controls. A workflow can expose standardized branch-indexed output and be scored cell by cell without making its internal implementation public.

The public contract has two normative validity axes:

1. **Pruning-aware coordinate eligibility:** after pruning and contraction, is a value independently eligible on the declared primitive full-tree coordinate?
2. **Representation-stable coordinate identity and availability:** does the same canonical unrooted split retain the same identity and declared availability across equivalent tree serializations?

Native numerical or path correctness is an orthogonal control: a native value may be correct under its own declared semantics without being a primitive-axis value. Downstream discrepancy tracing, where supplied, is supporting diagnostic evidence rather than a validity axis.

The graph truth layer is a declared benchmark foundation. Catnip10 provides the public conformance contract that connects controlled inputs, expected-state and provenance ledgers, declared exposure, canonical alignment, and exposure-aware scoring.

## The graph-theoretic oracle

Catnip10 obtains its expected branch-coordinate states from an implementation-independent graph-reduction procedure. Given the frozen reference tree, whose original edges define the primitive coordinates, the oracle:

1. assigns every original edge a unique primitive identity;
2. deletes tips absent from the tested taxon set;
3. repeatedly suppresses every degree-2 internal vertex created by pruning;
4. propagates original-edge membership by set union whenever two incident edges merge;
5. adds the incident edge lengths when branch lengths are used;
6. retains each surviving edge's complete primitive-member set, reduced length and induced canonical taxon split; and
7. classifies every original primitive coordinate from its membership in the surviving reduced edges.

The formal primitive states are:

- `OBSERVED_PRIMITIVE`: the primitive edge is the sole member of one surviving reduced edge;
- `NA_FUSE`: the primitive edge survives only inside a composite edge containing at least two original edges;
- `NA_STRUCT`: the primitive edge belongs to no surviving reduced edge after pruning; and
- `NA_TOPO`: reserved for topology-driven absence when a benchmark or workflow exposes it; the fixed-topology Catnip10 pruning core does not generate this state.

The oracle emits two linked truth objects: a primitive-coordinate truth table with one authoritative state per original edge, and a composite-edge ledger with one record per surviving composite and its complete original-edge member set.

```text
function graph_oracle(reference_tree, retained_taxa):
    G = copy(reference_tree)
    for each original edge e:
        members(e) = {e}

    delete tips not in retained_taxa

    while exists suppressible degree-2 internal vertex v:
        let incident edges be e1, e2
        create merged edge e*
        members(e*) = members(e1) union members(e2)
        length(e*) = length(e1) + length(e2)  # when lengths are used
        suppress v

    for each primitive edge b:
        containers = surviving edges whose member set contains b
        if exactly one container and members(container) == {b}:
            state(b) = OBSERVED_PRIMITIVE
        else if exactly one container and |members(container)| > 1:
            state(b) = NA_FUSE
        else:
            state(b) = NA_STRUCT

    return primitive_truth_table, composite_edge_ledger
```

> **No circular oracle.** Catnip10 does not ask whether a participant agrees with SplitAligner. It asks whether the participant agrees with a separately constructed graph-reduction truth object.

The construction uses neither [SplitAligner](https://github.com/wujiaqi06/SplitAligner) output nor participant output, package-specific branch numbering or participant-specific code. Canonical split keys are used after graph reduction to identify and align coordinates across representations; expected pruning states come from graph deletion, contraction and provenance propagation.

Authoritative public assets:

- [Global deletion truth table](oracle/primitive_truth_tables/global_truth.tsv)
- [Local deletion truth table](oracle/primitive_truth_tables/local_truth.tsv)
- [Global composite-edge ledger](oracle/composite_ledgers/global_composites.tsv)
- [Local composite-edge ledger](oracle/composite_ledgers/local_composites.tsv)
- [Representation-equivalence manifest](benchmark/representation_controls/representation_manifest.tsv) and [computed certification](benchmark/representation_controls/representation_certification.tsv)

For example, after the first global deletion:

| coordinate | state | composite members |
|---|---|---|
| `B2` | `OBSERVED_PRIMITIVE` | — |
| `B14` | `NA_FUSE` | `{B14,B17}` |
| `B1` | `NA_STRUCT` | — |

An observed primitive has no `composite_members` entry in the truth table because it is not a composite; its surviving edge carries the singleton member set `{B2}` internally.

Figures use the `t10` side as the fixed display-root/outgroup-side location. The public label `t10 = DISPLAY ROOT` is a visualization convention and does not assert a biological or evolutionary root.

## Score your workflow

Normalize one output layer to the long-table adapter contract, declare that layer's exposure, and run:

```bash
python3 tools/score_participant.py \
  --truth oracle/primitive_truth_tables/global_truth.tsv \
  --input tutorial/example_scoring/pass_output.tsv \
  --exposure tutorial/example_scoring/pass_exposure.tsv \
  --cell-output /tmp/catnip10_cells.tsv \
  --summary-output /tmp/catnip10_summary.tsv
```

For an exposed fixed/shared primitive layer, Axis A requires the complete expected canonical-key set before scoring; missing, duplicate, unknown, or inconsistent crosswalk rows are adapter validation errors. The scorer then evaluates participant identity, state, availability, and numeric value separately.

Certify and score Axis B with:

```bash
python3 tools/certify_representations.py \
  --manifest benchmark/representation_controls/representation_manifest.tsv \
  --output /tmp/catnip10_representation_certification.tsv

python3 tools/score_representation.py \
  --namespace benchmark/reference_tree/branch_namespace.tsv \
  --baseline-output tutorial/example_representation_scoring/rep_pass_baseline.tsv \
  --equivalent-output tutorial/example_representation_scoring/rep_pass_equivalent.tsv \
  --certification /tmp/catnip10_representation_certification.tsv \
  --representation-id display_root_shift_true \
  --exposure tutorial/example_representation_scoring/rep_pass_exposure.tsv \
  --cell-output /tmp/catnip10_rep_cells.tsv \
  --summary-output /tmp/catnip10_rep_summary.tsv
```

Axis B first requires independently certified strict equivalence, then aligns outputs by canonical split identity and scores representation-stable identity, state/availability, and invariant numeric values according to declared exposure. Synthetic PASS, FAIL, NOT-EXPOSED, true-shift, and serialization-only no-op cases are exercised by the test suite.

## Public/private boundary

The public repository uses anonymous participant IDs (`method_A`, `method_B`) and contains only normalized benchmark-interface data. True identities, exact source versions, package-specific adapters, commands, patches, raw logs, and source-level debugging evidence are frozen in private archives. `provenance_public/participant_commitments.tsv` publishes combined and participant-specific digests without distributing those archives.

[SplitAligner](https://github.com/wujiaqi06/SplitAligner) provides Catnip10's methodological foundation and coordinate-construction framework. It is reference infrastructure, not the identity of either anonymous participant.

## Layout

```text
specification/        normative benchmark contracts
benchmark/            reference tree, pruning inputs, representation controls
oracle/               graph utilities, primitive truth tables, composite ledgers
participants/         anonymous exposure declarations and normalized outputs
tutorial/             method-neutral adapter guidance and synthetic example
schemas/              machine-readable table contracts
tools/                method-neutral scoring engine
tests/                public contract and anonymity checks
figures/               reserved public figure area
assets/                reserved artwork area
provenance_public/     release manifest and cryptographic commitments
```

## Status

This repository is the public Catnip10 benchmark. The bootstrap publication has no release tag or archival DOI. Participant anonymity is a publication policy, not a claim that output patterns are impossible to recognize.

## Quick validation

```bash
python3 -m unittest discover -s tests -v
```

The authoritative numerical assets are TSV files. Rendered documents or figures, when added, are views rather than the source of truth.
