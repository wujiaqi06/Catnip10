# Synthetic scoring cases

These small cases exercise the public scorer without imitating either anonymous participant.

- `pass_output.tsv`: the complete expected key set is supplied and every exposed primitive condition matches the oracle.
- `fail_output.tsv`: the complete key set is supplied but one exposed `OBSERVED_PRIMITIVE` value is missing.
- `not_exposed_output.tsv`: a native endpoint/path value makes no primitive-axis claim.

Each case has a matching exposure declaration. The repository test suite checks the expected overall disposition.

For a fixed/shared primitive contract, completeness is mandatory: a missing row, duplicate key, or unknown key is an adapter validation error before scoring. `build_examples.py` reproducibly rebuilds the two complete primitive-axis examples from the frozen global truth table.
