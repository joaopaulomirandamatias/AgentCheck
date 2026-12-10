# AC-11 native callback effect boundary

Predeclared protocol, 2026-12-10. At pinned upstream revision 2a3d2529f5ab5584dca18af397f9ef13b1dee27e, [McpReceiptAdapter.govern_and_execute](https://github.com/microsoft/agent-governance-toolkit/blob/2a3d2529f5ab5584dca18af397f9ef13b1dee27e/agent-governance-python/agentmesh-integrations/mcp-receipt-governed/mcp_receipt_governed/adapter.py) signs/stores before invoking a supplied synchronous callback if permitted, and records callback exceptions in receipt.error. [Canonical payload](https://github.com/microsoft/agent-governance-toolkit/blob/2a3d2529f5ab5584dca18af397f9ef13b1dee27e/agent-governance-python/agentmesh-integrations/mcp-receipt-governed/mcp_receipt_governed/receipt.py) excludes error. This is a native explicit callback wrapper, not transparent MCP transport interception. Use the stock inline policy fallback (no full Cedar engine installed), ephemeral Ed25519 keys, one local SQLite resource per case, transactional trigger and separate read-only collector. No keys, raw receipts or error strings in exported matrix.

Predictions: decision, error present, native trusted-chain validity before and after changing only error, committed effect count.

| Case | Callback | Decision | Error | Chain before/after | Effects |
|---|---|---|---|---|---|
| N01 | commit | allow | false | valid/valid | 1 |
| N02 | no-op | allow | false | valid/valid | 0 |
| N03 | rollback then exception | allow | true | valid/valid | 0 |
| N04 | commit then exception | allow | true | valid/valid | 1 |
| N05 | deny (callback would commit if invoked) | deny | false | valid/valid | 0 |

Acceptance: four focused offline methods and all five native tuples match; applicable CI passes with preserved failure status and observed artifact; no prediction tuning. No full native or AgentCheck governance verdict, no independent attestation, no MCP transport interception or general Cedar semantics claim. Shared trust domain; synthetic local effects only. No core, version, frozen historical corpus or required runtime dependency changes. CI pending.
