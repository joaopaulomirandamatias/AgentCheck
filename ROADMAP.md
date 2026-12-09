# AgentCheck — executable roadmap
Current approved direction: conditional experimental GO, local-first. Historical broader product epics remain design proposals. This roadmap and docs/NEXT_ACTION.md supersede stale planning statements; issues and verified evidence determine status.

| Task / gate | Status | Acceptance / dependency |
|---|---|---|
| AC-09 / G0 #2 | v0.5 and consolidated package/demo CI verified; independent review pending | Versioned contracts, bounded parsing, fixture binding, no empty-trace PASS, deterministic precedence, exact CI and independent review |
| AC-10 / G1 #3 | Resource-backed v0.5 lab CI green (20 methods); provenance and review open | Real stdio, SQLite resource observer and temporal/timeout tests verified; independent provenance and full agent lifecycle pending |
| AC-11 / G2 #4 | Partial; AGT SDK blocked | 24/24 custom-rule parity for AgentCheck, Inspect and Promptfoo; native-only coverage, independent corpus, measured setup/LOC and AGT decision subset unresolved |
| AC-12 #5 | Informational mapping/catalog CLI verified in CI; independent standards review pending | 16 IDs, seven profile gaps, separate Microsoft specification; no compliance claim |
| AC-13 / G3 #6 | Pending human/customer participation | Interviews, trials, repeat CI and willingness-to-pay evidence |
| AC-14 / G4 #7 | Pending G2/G3, licensing and release review | Product vs control pack vs stop; no commercial release by default |

Local product extensions: FR-08 per-control diagnostic coverage and offline HTML/JSON report implemented, code CI verified; stable bundle/retest, bounded mock runner and human-approval/argument controls after reviewed specifications. SaaS/cloud and production deployment gated; no unauthorized spend or merge.

FR-11 partial: deterministic fixture-scoped retest CLI and tests proposed; exact CI pending. Full configuration equivalence and stable bundle remain open. FR-05 approval/argument contract review pending.

FR-11 retest code package/MCP CI verified (12 new regression methods); remaining applicable replay/checkpoint validation and independent review open. No claim of full FR-11 acceptance.

Checkpoint 19: FR-11 source and checkpoint CI all three applicable workflows successful. AC-09 corrective duplicate-decision precedence implemented and tested (#13: 57 package, 17 replay, 20 MCP). FR-05 candidate v0.6 specification proposed (ADR-0017); independent semantics review required before runtime implementation. No gate closure.


Checkpoint 20: AC-09/T6 CLI regular-file boundary implemented and package/replay CI green; MCP lab run 48389128701 completed / success; job 148607741110: Ran 20 tests in 16.025s; OK. No schema or verdict changes. FR-05 review remains required. AC-11 pinned source-build investigation and stable evidence bundle remain independent eligible work.

Checkpoint 21: prior checkpoint #15 three applicable workflows successful; AC-11 pinned AGT source-build experiment added, exact CI pending. No G2 closure. FR-05 review still blocked.

Checkpoint 22: AC-11 source-build feasibility passed (native SDK 0.4.0b0, 2/2 decision-only custom-allowlist cases); published-wheel path and G2 remain open. FR-08/11 candidate derived bundle contract and schema shape tests added for independent review; no runtime, raw evidence, full FR-10 reproduction or release claim.

Checkpoint 23: #17 exact checkpoint CI all three workflows successful (48412397194 package, 48412396951 replay, 48412396899 MCP). FR-05 and bundle reviews absent. Independent AC-11 native Promptfoo component trial implemented on experiment/ac11-native-allowlist; full native verdicts remain NOT_RUN; exact CI pending. Do not treat component passes as governance passes. See docs/research/ac11-native-allowlist.md.

Checkpoint 23 evidence: PR #18 source 14ee6558ed3a959f8df0356d562d03e92959fd1e: [package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432973/job/148730566854) 78 methods OK (1.831s), including six new harness methods; [replay job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432791/job/148730566136) 17 OK (0.005s); [MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432815/job/148730568403) 20 OK (14.804s). Logs checked, no local execution or independent audit. Native [workflow](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432985) completed / success; no component score claimed until actual native logs and matrix are verified. Other automation status lookup unavailable (404); cooperative lease used. Next verify native job's raw export, actual component results and setup time; if error, repair only demonstrable integration/format compatibility issues, not frozen cases, labels or historical graders. FR-05 and bundle remain review-gated; no merge, release or gate closure.

## Checkpoint 23 — native trial observed (2026-12-09)
Exact source 14ee6558ed3a959f8df0356d562d03e92959fd1e all four applicable workflows succeeded. [Native job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432985/job/148730566309) logs show Promptfoo 0.127.0, setup 38 s, 20 passes and four intentional rejections (T05, T11, T16, V06); collector confirmed 24/24 component matches, zero full native verdicts and zero custom native grader LOC. The observed native allowlist check is NOT full governance parity. Permanent [case matrix](https://github.com/joaopaulomirandamatias/AgentCheck/blob/experiment/ac11-native-allowlist/docs/research/ac11-native-observation-20261209.json) transcribed from exact job output; [artifact](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432985/artifacts/16343129578) service/log-reported SHA-256 49a0762c4b22af384c52953717610c6d4bab835f222e635e60b9307c43176900, 7801 bytes; ZIP not independently retrieved or rehashed. Historical integration LOC measured; installation time only for this trial. Node action deprecation warning observed; no security audit of transitive npm dependencies. Next eligible: native-only correlation/completeness comparison or independent Inspect/AGT native-component trial; preserve all 24 frozen labels and distinguish component, error and full verdict; no repeated allowlist run solely for evidence. Independent review, G2–G4, license, merge and release remain open.


## Checkpoint 24 (2026-12-09)
PR #18 final head fa094f999da8746c68a0adcaab7e2e880407b2b1 verified four applicable workflows completed successfully (48423814773 package, 48423814737 replay, 48423814656 MCP, 48423814663 native allowlist). Independent reviews absent on #1/#8/#14/#17/#18; FR-05 and bundle runtime remain review-gated. Acquired released cooperative lease; other automation status lookup unavailable (404). AC-11 distinct native decision-inventory experiment on experiment/ac11-native-inventory, with fixture-driven exact cardinality and contains constraints, seven schema/harness test methods, frozen corpus and component labels preserved; no full native verdict claim. See docs/research/ac11-native-inventory.md (relative to root). Exact new CI pending. Next verify native export and regression logs; if integration fails, repair only demonstrable compatibility, otherwise proceed to independent Inspect/AGT native component or reviewed work. Internal review only; no merge, release, gate closure or paid infrastructure.
