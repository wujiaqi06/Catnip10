# Synthetic Axis-B scoring cases

These fixtures compare normalized output from the baseline representation with output from the independently certified `display_root_shift_true` representation. Rows are aligned by canonical split identity, never raw position.

- `rep_pass`: all exposed coordinate availability and invariant numeric values are unchanged; expected overall `PASS`.
- `rep_fail_availability`: one complete row changes from numeric to missing; expected overall `FAIL`.
- `rep_fail_numeric`: one retained invariant numeric value changes; expected overall `FAIL`.
- `rep_not_exposed`: a native path layer declares no fixed/shared primitive representation contract; expected overall `NOT-EXPOSED`.

If a coordinate is unavailable in both representations, its availability comparison may pass while its numeric disposition is `NOT-EXPOSED`: no retained numeric pair exists to compare.

The separate `display_root_shift_request_noop` tree certifies `serialization_changed=TRUE` and `actual_display_root_shift=FALSE`. The scorer rejects it as a true display-root challenge.

Rebuild the TSVs with `build_examples.py`. Run a case with:

```bash
python3 tools/score_representation.py \
  --namespace benchmark/reference_tree/branch_namespace.tsv \
  --baseline-output tutorial/example_representation_scoring/rep_pass_baseline.tsv \
  --equivalent-output tutorial/example_representation_scoring/rep_pass_equivalent.tsv \
  --certification benchmark/representation_controls/representation_certification.tsv \
  --representation-id display_root_shift_true \
  --exposure tutorial/example_representation_scoring/rep_pass_exposure.tsv \
  --cell-output /tmp/catnip10_rep_cells.tsv \
  --summary-output /tmp/catnip10_rep_summary.tsv
```
