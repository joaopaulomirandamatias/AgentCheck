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

## Checkpoint 41: failure localization (2026-12-10)

Source PR #35 head 58e8bdb8971e6b4d826b271c2b7f3b350324f209: [native run](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48528129201) failed; package, replay and MCP workflows succeeded. Native SDK returned reserved runtime error for all cases in the previous inspection; no valid native policy decisions were established. The pinned ACS alpha.4 [OPA runner](https://github.com/responsibleai/agent-control-spec/blob/e56d0050c5c1f462be6bde3b389e56ae4f04fdc8/engine/src/opa.rs) invokes `opa eval --format json --stdin-input --bundle ...`; the SDK masks the subprocess detail in the returned reason. The diagnostic addition invokes the verified OPA binary separately on the exact local case bundle, using SDK policy input if present, otherwise an explicitly labelled empty-input compile probe. It captures bounded stdout/stderr and exit code, or timeout/spawn error. No diagnostic output can satisfy a scored SDK prediction. Acceptance: two new offline methods cover command/input/output bounds and non-verdict failure accounting; native run must expose diagnostics on runtime errors, retain failing CI for unmet scored criteria, and preserve the nine predictions. This is a diagnostic implementation, not a proved fix or a new competitive result. Root cause remains open until actual native diagnostics are inspected.

## Checkpoint 42: stock IFC bundle correction (2026-12-10)

Exact PR #36 source 11719a6f84dead0263bc3db0d7340bee2b702251, [native job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48548737332/job/149159727253): all 13 diagnostics reported `rego_type_error: undefined function data.agt.ifc.verdict_propagating` at agt_default.rego:44. Nine harness methods passed, but no valid native decisions were established. At the unchanged pinned upstream revision, agt_default imports data.agt.ifc; ifc.rego declares package agent_control_specification.lib.ifc, while agt_ifc.rego declares package agt.ifc and defines verdict_propagating. Correct the local module inventory and workflow digest inventory to use the unmodified agt_ifc.rego. No policy source, predictions, SDK, OPA, or core changes. Acceptance: explicit inventory regression, digest list agreement, actual SDK CI with all nine scored cases matching and four exploratory outcomes retained; any remaining errors or mismatches must remain visible. New native result pending.
