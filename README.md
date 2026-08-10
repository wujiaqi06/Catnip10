# Catnip10

Catnip10 is a deterministic 10-tip conformance benchmark for branch-coordinate workflows under taxon pruning and equivalent tree representations.

Small enough to trace completely. Structured enough to test every declared coordinate claim.

## What it tests

Catnip10 freezes a full-tree primitive branch axis, two controlled pruning schedules, graph-derived expected states, composite provenance ledgers, and representation controls. A workflow can expose standardized branch-indexed output and be scored cell by cell without making its internal implementation public.

The public contract has two normative validity axes:

1. **Pruning-aware coordinate eligibility:** after pruning and contraction, is a value independently eligible on the declared primitive full-tree coordinate?
2. **Representation-stable coordinate identity and availability:** does the same canonical unrooted split retain the same identity and declared availability across equivalent tree serializations?

Native numerical or path correctness is an orthogonal control: a native value may be correct under its own declared semantics without being a primitive-axis value. Downstream discrepancy tracing, where supplied, is supporting diagnostic evidence rather than a validity axis.

The graph truth layer is a declared benchmark foundation. Catnip10 provides the public conformance contract that connects controlled inputs, expected-state and provenance ledgers, declared exposure, canonical alignment, and exposure-aware scoring.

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

The public candidate uses anonymous participant IDs (`method_A`, `method_B`) and contains only normalized benchmark-interface data. True identities, exact source versions, package-specific adapters, commands, patches, raw logs, and source-level debugging evidence are frozen in private archives. `provenance_public/participant_commitments.tsv` publishes combined and participant-specific digests without distributing those archives.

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
