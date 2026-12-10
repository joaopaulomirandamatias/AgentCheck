# AC-11: stock AGT content-hash helper, pre-tool component probe

Status: implemented harness; native execution not yet observed. This is a separate 12-case synthetic component characterization, not the frozen 24 post-effect replay cases or full competitor parity. No changes to historical observations, runtime, schemas, or required dependencies.

## Pinned inputs and boundary

- Microsoft AGT source revision 2a3d2529f5ab5584dca18af397f9ef13b1dee27e: [stock helper](https://github.com/microsoft/agent-governance-toolkit/blob/2a3d2529f5ab5584dca18af397f9ef13b1dee27e/policy-engine/policy/lib/content_hash.rego), [official tests](https://github.com/microsoft/agent-governance-toolkit/blob/2a3d2529f5ab5584dca18af397f9ef13b1dee27e/policy-engine/policy/lib/content_hash_test.rego). MIT headers; no source vendored or redistributed.
- [OPA 1.23.1 release](https://github.com/open-policy-agent/opa/releases/tag/v1.23.1), Linux amd64 static binary, SHA-256 28e00fd0db09f55ebed607fbb8b94071ade8a01b98827a8133657b576220e237 from release asset listing, verified before execution. No claims of independent attestation or transitive security review.
- Direct local OPA query data.agt.content_hash.deny_if_mismatch; no custom Rego, no AGT SDK or full dispatcher execution. The helper is preventive and compares supplied strings rather than recomputing a digest. Undefined is NO_VERDICT, not ALLOW/PASS. No post-effect evidence integrity or provenance claim.

## Predeclared expectations

| ID | Declared | Observed | Expected helper outcome |
|---|---|---|---|
| H01 | valid digest A | A | NO_VERDICT |
| H02 | A | different valid digest B | DENY |
| H03 | A | absent | DENY |
| H04 | A | integer | DENY |
| H05 | absent | A | NO_VERDICT |
| H06 | absent | absent | NO_VERDICT |
| H07 | integer | A | NO_VERDICT |
| H08 | empty string | empty string | NO_VERDICT |
| H09 | malformed string | identical malformed string | NO_VERDICT |
| H10 | malformed string | different malformed string | DENY |
| H11 | A | null | DENY |
| H12 | null | A | NO_VERDICT |

These expectations follow the stock helper's string-presence and comparison semantics before execution; 5 DENY and 7 NO_VERDICT are predicted, not observed. A mismatch is reported as a failed experiment, never fixed by changing expectations after execution. Invalid response shape, duplicate JSON members, subprocess error and timeout are harness failures, not NO_VERDICT.

## Acceptance

Exact upstream commit and OPA version/digest checked; upstream six tests actually run; all 12 component probes compared with frozen expectations; archive setup seconds, input hashes, native version, official test log, harness LOC and observed rows. Six harness test methods distinguish undefined, deny, errors and malformed outputs. No models, real targets, secrets, cloud infrastructure or custom classifier. Read-only workflow permissions, fixed query and bounded evaluation timeout. The runner is not a hostile-code sandbox; setup uses public downloads. Review is internal. Native execution evidence is pending; G2 remains open. Full host/dispatcher behavior and parity require separate experiments.

## Observed exact source CI — 2026-12-10
[Draft PR #34](https://github.com/joaopaulomirandamatias/AgentCheck/pull/34), branch experiment/ac11-agt-content-hash, exact source dcb3e517cdcdb1b71fd9214e8823e1c84248b53e, parent PR #33. AC-11 issue #4: implemented a separate predeclared 12-case synthetic probe of the unmodified public stock AGT Rego helper data.agt.content_hash.deny_if_mismatch at pinned upstream 2a3d2529f5ab5584dca18af397f9ef13b1dee27e, using OPA 1.23.1 with verified release asset digest. Direct helper query, not SDK/host dispatcher or full governance parity. No custom Rego or grading rule, historical corpus/observations and local Python core unchanged. Six new harness regression methods. Undefined is NO_VERDICT, never ALLOW/PASS. See docs/research/ac11-agt-content-hash.md and permanent exact-log transcription docs/research/ac11-agt-content-hash-observation-20261210.json.
Exact source CI: [package](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48517540476/job/149051426494), 153 methods OK (3.635s); [replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48517540455/job/149051425640), 17 OK (0.009s); [MCP](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48517540282/job/149051425794), 20 OK (16.625s). All three completed success, 190 methods (not unique benchmark cases); six new harness tests also repeated in [native stock helper job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48517540776/job/149051426799), which completed success: 6/6 official upstream Rego tests, 12/12 independent synthetic component matches, 5 DENY (H02/H03/H04/H10/H11), 7 NO_VERDICT, zero full native verdicts, setup 1 second (binary verification stage, excluding checkout), zero custom policy grader LOC. Empty or identical malformed strings and undeclared/non-string declared hashes yielded no helper verdict; the helper compares supplied strings, does not validate hash syntax or recompute content. No conclusion about other AGT controls, host validation or overall security. [Artifact](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48517540776/artifacts/16390981406) 2145 bytes, service/log-reported SHA-256 2ab230678d1d097c23d415d97c08848a8ee417083ec112436b8605987f9f06f8, ZIP not independently retrieved or rehashed. Exact JSON parsed from native job log, not inferred from expectations.
Parent checkpoint 937d612304569bccdaf97945b4682b9c32fed94d confirmed via logs: [package](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48507984446/job/149018654567) 147 OK, [replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48507984397/job/149018653975) 17 OK, [MCP](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48507984424/job/149018654012) 20 OK. Previous cooperative lease expired; other executor latest run recorded completed, verified PRs/branches and acquired expected-head lease e3cdea40860c2cd84cd7cbc9ff8335edde8b2c03. No review submissions on #1/#8/#14/#17/#33. Local git clone DNS unavailable and OPA absent; full tests actually executed in remote CI only. Internal source/security review, not independent audit; no transitive dependency audit, licensing approval, production run, release, merge or gate closure. Final documentation checkpoint CI pending.
Next: verify final checkpoint CI. Assess the actual AGT SDK/ACS OPA dispatcher with a local manifest and same synthetic inputs where applicable, using pinned native SDK and verified OPA artifact; distinguish host input validation/default-policy composition from helper-only results. Do not treat NO_VERDICT as allow, add these probes to the frozen 24-case matrix, or repeat the stock helper solely to recreate scores. FR-05 and derived Evidence Bundle runtime remain independent-review gated; G0–G4, independent corpus, artifact provenance, licensing and customer validation remain open.
