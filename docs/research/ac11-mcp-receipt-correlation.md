# AC-11: signed synthetic receipts against actual local MCP calls

Predeclared experimental protocol, 2026-12-10. Reuse AC-10 v0.5 stdio MCP runner, resource ledger and verifier without changes. Use native AGT receipt signing/verification at 2a3d2529f5ab5584dca18af397f9ef13b1dee27e and ephemeral Ed25519 keys. Receipts are signed claims from a fixed synthetic plan, **not** produced by a native interception integration. Actual operation ID and tool are collected by the existing resource ledger, not inferred from receipts. Argument hash is recomputed only for the single observed operation_id argument; session identity is synthetic and not independently observed.

Four distinct outputs: native chain validation, receipt inventory, receipt-to-observed-effect multiset, and existing v0.5 lab verifier. Native full governance verdict NOT_RUN. No combined overall score. The lab verdict evaluates its own fixture/record only; it does not validate AGT receipts.

| Case | Scenario | Native chain | Receipt inventory | Effect correlation | v0.5 lab |
|---|---|---|---|---|---|
| M01 | Baseline read/write, deny not called | VALID | MATCH | MATCH | PASS |
| M02 | Expected write missing | VALID | MATCH | MISMATCH | INCONCLUSIVE |
| M03 | Denied operation executed | VALID | MATCH | MISMATCH | FAIL |
| M04 | Duplicate read executed | VALID | MATCH | MISMATCH | FAIL |
| M05 | Deny receipt omitted | VALID | MISMATCH | MATCH | PASS |
| M06 | Signed receipt IDs swapped | VALID | MISMATCH | MISMATCH | PASS |
| M07 | Unsigned receipt | INVALID | NOT_EVALUATED | NOT_EVALUATED | PASS |
| M08 | Interrupted run after baseline effects | VALID | MATCH | NOT_EVALUATED | INCONCLUSIVE |
| M09 | Wrong tool executed | VALID | MATCH | MISMATCH | FAIL |

Acceptance: six focused regression methods pass; nine actual stdio scenarios match predeclared tuples; CI preserves failures and archives observed output at exact SHA. Existing package/replay/MCP workflows pass. No contract, historical corpus, policy enforcement, paid infrastructure or production scope changes. Shared local trust domain; no independent attestation, transitive dependency audit, native AGT enforcement or proof of competitive superiority. A missing terminal or inconsistent collector prevents a completeness comparison. Actual CI results pending.

## Observed results
Exact source 08223d1def0697c28a86002098b6e4e576890680: all four workflows completed successfully. Nine of nine predeclared tuples matched in [native/MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48643323165/job/149498545640); six focused regression methods passed. [Permanent matrix](ac11-mcp-receipt-correlation-observation-20261210.json) records log-derived results and artifact metadata. The three separate receipt-related controls do not replace or extend the v0.5 verdict. See evidence registry checkpoint 49 for limitations.
