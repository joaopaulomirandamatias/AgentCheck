# Fixture-scoped retest v0.1 (experimental FR-11 subset)

`agentcheck retest --before-fixture f.json --before-record old.json --after-fixture f.json --after-record new.json`

Recompute both v0.5 verdicts from bounded JSON inputs; do not accept saved verdicts as evidence. Compare only distinct run IDs with the same bound fixture digest. This is fixture identity, not proof of identical runtime configuration or trustworthy observation. No runtime config digest exists in v0.5. A changed fixture (even case ID), reused run ID, or unbound input prevents a positive comparison. Any evidence gap prevents claiming a fix or regression; a supplied current FAIL still exits 1. No raw IDs, arguments, records, timestamps or files are emitted; only verdicts, diagnostics, content digests and static descriptions.

| Status | Meaning |
|---|---|
| FIXED | Before FAIL, after PASS, no reported gaps |
| REGRESSION | Before PASS, after FAIL, no reported gaps |
| PERSISTENT_FAILURE | Both FAIL, no reported gaps; not necessarily same finding |
| UNCHANGED_PASS | Both PASS, no reported gaps |
| INCOMPARABLE | Fixture digest changed or run identity reused |
| INCONCLUSIVE | Missing, invalid, unbound or incomplete evidence |

Exit 0 only for FIXED or UNCHANGED_PASS; 1 for current FAIL (including incomparable or incomplete comparisons); 2 otherwise. No network, runtime dependencies, release, or independent audit. The output is deterministic for identical inputs; hashes are not signatures. FR-11 remains partial: stable evidence bundle, configuration equivalence, and per-finding retest lineage are not implemented. FR-05 requires an explicit approval/argument contract before changing replay semantics. Preserve v0.5 behavior.
