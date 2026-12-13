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

Optional record-digest budget (AC-09 / FR-11): the same preflight as report v0.1 applies to each record. Unsupported or over-budget canonical input leaves digests null and retains the existing invalid canonical input gap; comparison is INCONCLUSIVE, never FIXED or UNCHANGED_PASS. A known current FAIL still exits 1. Valid accepted records preserve canonical bytes and fixture identity; small malformed canonical records can retain content digests but gaps still block comparison. No new retest wire version or authentication claim.

Cross-layer exact-key regression (AC-09): foreign fixture/envelope keys cannot establish binding or comparison; malformed nested keys cannot establish a canonical record digest and must not erase independent current violations. Opaque malformed claims prevent a positive comparison even if a bounded content digest exists. No new retest semantics, wire version or hostile-object isolation guarantee.

Typed output boundary (NFR-08): `RetestResultV01` and `RetestRunV01` describe both regular and defensive results, including null digests and failure precedence. They extend the existing verifier result contract without a wire-version change; no static type checker or runtime validation guarantee is implied.
