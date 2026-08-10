# Audit your method

1. Read the validity and exposure contracts.
2. Choose a frozen pruning schedule and use its supplied input trees unchanged.
3. Declare the coordinate semantics of each output layer.
4. Convert the output to the adapter contract without renaming native semantics.
5. Run `tools/score_participant.py` against the matching primitive truth table and exposure row.
6. Confirm adapter validation and the complete expected denominator before interpreting participant dispositions.
7. For Axis B, certify the equivalent representation and run `tools/score_representation.py` on baseline and challenge outputs.
8. Inspect participant identity, state, availability, and numeric dispositions separately.
9. Where applicable, compare native objects with an independently specified native control or composite ledger.
10. Preserve the cellwise report, aggregate report, certification, and provenance record for the exact run.

Do not infer primitive-coordinate validity from numerical plausibility, non-extreme values, or successful downstream model fitting.
