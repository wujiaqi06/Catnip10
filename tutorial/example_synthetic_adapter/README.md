# Synthetic adapter example

This directory contains a deliberately generic example. It converts a wide table keyed by `B1` through `B17` into the public long-table interface and obtains canonical identities from the frozen branch namespace. It does not call or imitate either audited participant.

Run:

```bash
python3 synthetic_adapter.py \
  example_input.tsv \
  ../../../benchmark/reference_tree/branch_namespace.tsv \
  example_output.tsv
```
