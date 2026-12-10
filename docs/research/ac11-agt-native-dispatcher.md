# AC-11: actual AGT SDK stock default-policy dispatcher

Status: implementation proposed; exact CI and native observations pending. This is a distinct preventive pre-tool experiment, not a post-effect replay or full governance verdict. The original helper, two-case custom-dispatcher experiment and frozen 24-case benchmark are unchanged.

## Inputs and acceptance

Pinned public AGT revision 2a3d2529f5ab5584dca18af397f9ef13b1dee27e, native Python host SDK 0.4.0b0 built with locked Cargo and verified native import, OPA 1.23.1 verified against the previously recorded release SHA-256. Use the unmodified stock agt_default and nine imported library modules, a local manifest, and a data document enabling content-hash and a two-call budget. No custom policy dispatcher, Rego, annotator, approval resolver, model, target tool execution or remote manifest. See upstream policy-engine/docs/acs-retarget.md and sdk/python/README.md at the pinned revision.

Predeclared scored predictions (native policy decision and exact reason):

| ID | Case | Decision | Reason |
|---|---|---|---|
| D01 | equal valid strings, count 0 | allow | absent |
| D02 | mismatched valid strings, count 0 | deny | tool_content_hash_mismatch |
| D03 | missing observed hash, count 0 | deny | tool_content_hash_mismatch |
| D04 | absent declaration, observed valid string | allow | absent |
| D05 | both absent | allow | absent |
| D06 | disabled hash enforcement, mismatch | allow | absent |
| D07 | equal strings, count at limit | deny | budget_tool_calls_exceeded |
| D08 | mismatch and count at limit | deny | budget_tool_calls_exceeded |
| D09 | mismatch, count below limit | deny | tool_content_hash_mismatch |

D10 equal malformed strings, D11 integer observation, D12 integer declaration, D13 null observation are exploratory host-validation probes, excluded from the scored denominator. Record actual construction/evaluation error types or native decisions, never substitute a helper output. Runtime or host errors cannot satisfy a predicted policy deny. The native SDK may validate inputs differently from the direct helper; discrepancies are evidence, not a reason to change the frozen predictions.

Acceptance: verify exact upstream/SDK/OPA inputs, all nine scored matches or report mismatch; record four separate exploratory outcomes and preserve native decision reason. Seven offline harness methods exercise manifest projection, absent versus null, exact copied modules, decision/reason identity and runtime-error accounting. Native SDK/OPA evidence is distinct from these unit tests. Upload the result and input digests via read-only PR CI. No upstream source or wheel redistributed. Build dependency resolution and runner are not fully reproducible or independently audited; PyYAML is version-pinned but not hash-pinned. The runner uses public registries for setup; no hostile-code containment claim. G2 remains open; no merge or release.
