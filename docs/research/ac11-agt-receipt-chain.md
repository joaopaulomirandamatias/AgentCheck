# AC-11 — native AGT offline receipt-chain verification

Status: predeclared component probe; execution not yet observed. Pinned [native receipt library](https://github.com/microsoft/agent-governance-toolkit/blob/2a3d2529f5ab5584dca18af397f9ef13b1dee27e/agent-governance-python/agentmesh-integrations/mcp-receipt-governed/mcp_receipt_governed/receipt.py) at 2a3d2529f5ab5584dca18af397f9ef13b1dee27e; MIT headers, checkout only, no vendored source. Uses native ReceiptStore.export(), GovernanceReceipt, sign_receipt and verify_receipt_chain with explicitly trusted synthetic signer. Isolated CI cryptography 46.0.7; transitive wheels not independently audited. No real tool invocation, private keys persisted, policy evaluation or full product verdict. Generated ephemeral test keys never printed or exported. The native API receives reconstructed receipt objects; the separately exported payload_hash field is not independently evaluated in this trial. CLI parity is not tested.

## Frozen expectations (before execution)

| ID | Scenario | Expected chain result |
|---|---|---|
| R01 | three signed contiguous receipts, native export round trip | CHAIN_VALID |
| R02 | empty list | CHAIN_VALID |
| R03 | valid prefix, last receipt absent | CHAIN_VALID |
| R04 | middle receipt removed | CHAIN_INVALID |
| R05 | reordered receipts | CHAIN_INVALID |
| R06 | duplicate receipt ID, valid signature and parent | CHAIN_INVALID |
| R07 | altered signed tool name | CHAIN_INVALID |
| R08 | missing signature | CHAIN_INVALID |
| R09 | signer outside configured trust list | CHAIN_INVALID |
| R10 | signed denial | CHAIN_VALID |
| R11 | signed linked receipt in different session | CHAIN_VALID |
| R12 | self-attested receipts, external authorization required | CHAIN_INVALID |

Expected 5 valid/7 invalid, not observed yet. Empty and valid prefix behavior are expected from the documented error-list API without externally trusted inventory or terminal commitment. Chain validity does not assert authorization, effect occurrence, fixture completeness or overall governance PASS. A denial can be a correctly signed receipt. Session mixing is a separate property from chain contiguity. No claim of vulnerability in the overall toolkit. External authorization success/expiry and CLI differences are not tested here. No custom policy grader: only translation of native error-list emptiness; harness creates inputs and checks frozen predictions. Unexpected output/exception/timeout fails execution rather than inventing results.

## Acceptance and evidence

Verify exact upstream checkout, record module hashes and installed crypto version; execute all 12 native probes, archive result rows and setup time; four offline regression methods cover fixed inventory, error-list contract and preservation of disagreement. All applicable CI workflows must succeed before acceptance. Preserve original 24-case paired corpus and all other historical probes; this is a distinct receipt-integrity component study. No new AgentCheck runtime dependencies, contracts or gate closure. Internal review only. Independently authored corpus and review remain required.
