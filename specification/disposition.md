# Disposition contract

The allowed dispositions are:

- `PASS`: the workflow is exposed to the tested coordinate contract and satisfies the specified benchmark condition.
- `FAIL`: the workflow is exposed to the tested coordinate contract and violates the specified benchmark condition.
- `NOT-EXPOSED`: the workflow's declared native estimand does not claim the tested coordinate contract.
- `UNRESOLVED`: the benchmark cannot adjudicate the contract because required evidence or a valid test precondition is unavailable.

Adapter/input validation is separate from participant conformance. A valid canonical crosswalk can receive adapter-validation `PASS` without awarding the workflow participant-level identity `PASS`. Conversely, a missing expected row is an input error, not `NOT-EXPOSED`.

`FAIL` applies to a declared claim at a specified interface, not to an entire software package. `NOT-EXPOSED` is not a euphemism for missing data. A native endpoint/path object is not assigned primitive-axis `FAIL` when no primitive alignment is claimed. Existence and mechanism within Catnip10 do not establish real-world prevalence.
