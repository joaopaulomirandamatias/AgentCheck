# AC-11 — native receipt CLI versus library

Predeclared independent synthetic component experiment, not yet observed. Pinned upstream revision 2a3d2529f5ab5584dca18af397f9ef13b1dee27e: [CLI](https://github.com/microsoft/agent-governance-toolkit/blob/2a3d2529f5ab5584dca18af397f9ef13b1dee27e/agent-governance-python/agentmesh-integrations/mcp-receipt-governed/scripts/verify_receipts.py) and native library. The CLI validates signatures with embedded public keys and accepts trusted **authorizer** keys; unlike the library invocation with a trusted signer list, no signer trust list argument is offered. The CLI checks a nonempty exported payload_hash; the typed library reconstructs the payload without that export-only field. Duplicate ID detection is present in the library, not in the CLI loop. These are source-derived hypotheses for the pinned configuration, not a vulnerability claim.

| Case | Synthetic export | CLI exit predicted | Library predicted |
|---|---|---|---|
| C01 | intact signed chain | 0 | valid |
| C02 | empty | 0 | valid |
| C03 | valid prefix | 0 | valid |
| C04 | omitted middle | 1 | invalid |
| C05 | duplicate ID, valid links and signatures | 0 | invalid |
| C06 | different signer, library configured trust | 0 | invalid |
| C07 | incorrect exported payload hash | 1 | valid |
| C08 | absent exported payload hash | 0 | valid |
| C09 | unsigned last receipt | 1 | invalid |
| C10 | required external authorization absent | 1 | invalid |

Acceptance: exact upstream checkout, native CLI subprocess with timeout, native library on the same synthetic rows, strict JSON and exit-code consistency, all ten predictions recorded without relabeling, five harness regression methods and applicable CI green. CLI text diagnostics precede JSON by design; parse the final document and verify its per-receipt consistency. Exit 2, unexpected output or exceptions are operational errors, not policy denials. Keys are ephemeral and never persisted; only signed synthetic exports in a temporary directory, deleted on completion. No actual tool calls, no paid services, no custom policy grader, no required AgentCheck dependency or contract changes. No independently expected effect inventory or full governance verdict; no comparison score on original 24-case corpus. Dependency audit and independent review remain open.
