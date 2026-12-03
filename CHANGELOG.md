# Changelog

## Unreleased

- Required finite, nonnegative numeric tolerances at submission load time and made Axis-B command-line validation errors consistent with Axis A. Non-finite comparison values now fail numeric scoring.
- Rejected duplicate or empty tip labels before representation-equivalence certification, including invalid baseline trees; existing valid certification assets and participant ledgers are unchanged.
- Added regression controls for finite signed values, zero tolerance, invalid numeric inputs, and invalid representation trees.
- Promoted the implementation-independent graph-theoretic oracle, pseudocode, no-circularity rule and direct truth/ledger links in the public README.
- Replaced ambiguous `observed` state labels with the formal `OBSERVED_PRIMITIVE`, `NA_FUSE`, `NA_STRUCT`, and reserved `NA_TOPO` machine-readable contract without changing coordinate classifications.
- Defined Axis-B numeric equality as `NOT-EXPOSED` when both equivalent representations lack a retained numeric value.
- Closed the README certification-to-scoring provenance chain and linked SplitAligner as the methodological foundation.
- Added canonical repository metadata and a minimal public GitHub Actions test workflow.
- Enforced complete Axis-A fixed/shared-coordinate submissions and hard-rejected missing, duplicate, unknown, or inconsistent keys.
- Separated adapter validation from participant conformance; non-claiming Method B identity is now `NOT-EXPOSED`.
- Added an independently certified true display-root-shift fixture and retained the serialization-only no-op as a regression control.
- Added an executable Axis-B representation scorer with synthetic PASS, availability FAIL, numeric FAIL, NOT-EXPOSED, and no-op tests.
- Removed the participant-identifying downstream residual label from the public trace.
- Recertified the public contract around pruning-aware coordinate eligibility and representation-stable coordinate identity/availability.
- Added an exposure-aware method-neutral scorer with separate identity, state, availability, and numeric dispositions.
- Replaced legacy manuscript-era audit labels with neutral diagnostic codes and normative dispositions.
- Added independent display-root-signature certification and a serialization-changed/no-display-root-shift regression control.
- Added participant-specific private provenance commitments for future selective disclosure.
- Fixed the public display convention at the `t10`/outgroup side and reserved the non-biological label `t10 = DISPLAY ROOT` for mascot artwork.
- Rebuilt the public candidate as a cleanroom export.
- Added normative validity, exposure, representation, scoring, and disposition contracts.
- Added controlled benchmark inputs, canonical split identities, primitive truth tables, and composite ledgers.
- Added anonymous normalized participant outputs and public provenance commitments.
- Added public contract, representation, manifest, and anonymity tests.

No release tag or archival DOI has been created.
