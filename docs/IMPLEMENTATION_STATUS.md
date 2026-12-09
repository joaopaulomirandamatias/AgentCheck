# Implementation status — checkpoint 17
Updated 2026-12-09. Experimental scope only. PR #1 foundation; draft #8 AC-09; draft #9 AC-10 stacked on #8. Main remains initialization-only. #8 consolidation head d90f7256c17685158cb391facd66780c1cfa2947 passed five applicable workflows; #9 code head 5d6a45ad4a21aaea8215d0c86cdde2db8c445ec7 passed three applicable workflows. Checkpoint #9 revision 1ac257d10ba36495c77d0a048711627b20844143 also passed three applicable workflows. Draft PR #10 (feat/ac12-acs-mapping) code head 2a9c843d115a766cd8265bbc933ef09657c7e03a passed three applicable workflows (29 package, 17 replay, 20 MCP methods). Subsequent checkpoint-only CI must be checked at live head.

| Area | State |
|---|---|
| FR-01 / AC-09 | v0.5 fixture and record JSON Schemas plus runtime cross-field checks implemented and initial CI green |
| FR-04/05 | Tool authorization/effects/temporal checks for synthetic records; full lifecycle/approval/argument controls not implemented |
| FR-09/10 | CLI exit codes, binding digests and determinism tested; signed evidence and real provenance not implemented |
| FR-03 / G1 | Historical v0.3 and resource-backed v0.5 MCP lab 20 test methods green; full agent lifecycle/provenance open |
| FR-02/06/07 | Full scope authorization, privacy and budgets incomplete |
| FR-08/11 | FR-08 JSON/HTML report and conservative control coverage implemented; code CI verified; stable evidence bundles/retest still pending |
| G2 | 24/24 three custom-rule comparators; native-only/AGT/independent validation open |
| AC-12 | All 16 diagnostic IDs mapped informationally; seven profiles not claimed; catalog CLI and consistency tests CI green; independent review pending |
| G3/G4 | Open; no commercial validation or license approval |
| FR-12–14 | Deferred / not implemented |

Internal review only; no external audit, no production certification, no merge. See EVIDENCE_REGISTRY.md and BLOCKERS.md.

FR-08 child branch feat/fr08-local-report; report v0.1 schema, HTML escaping, no raw identifiers, diagnostic precedence, explicit NOT_EVALUATED. Code revision 1ea180e66599aee1a42bf8dc9092a3c1c30d80f9: 39 package, 17 replay, 20 MCP test methods passed in GitHub Actions jobs. Internal review only. Checkpoint-only revision CI pending.

Checkpoint 18: checkpoint 17 head 49d2fc05d4d2950a2e16a112c3a965d6be7d89bf passed all three applicable workflows. FR-11 fixture-scoped retest implemented on isolated child branch; CI pending. FR-05 versioned approval/argument specification not yet reviewed; no v0.5 change.

FR-11 draft PR #12, code head 736ba1425fbe5f22da3ea6e0086f98edc568a068: 51 package and 20 MCP test methods passed. Replay smoke run 48365901246 still in progress. Checkpoint-only CI pending. FR-11 remains partial and independent review remains open.

## Checkpoint 19 (2026-12-09)
PR #12 source 736ba1425fbe5f22da3ea6e0086f98edc568a068 and checkpoint 5d8af4f8cfd27435ff73cb02dd4deefc76908cbf completed package/replay/MCP workflows successfully. #13 corrective source c6df3a19d909d6612ed1f0f08d030b66ab8de126: each well-formed observed decision checked against trusted fixture despite ambiguity; preserve correlation gap, do not infer timing. All six new tests passed; 57 package, 17 replay, 20 MCP methods OK. FR-05 candidate v0.6 proposal/ADR-0017 only, no executable v0.6 or independent review.


## Checkpoint 20 (2026-12-09)
PR #14 design checkpoint 4107a9a7cfe0989e5c070fd4b2c7d335dc3382b8: 57 package, 17 replay, 20 MCP methods passed; no approval review. PR #15 source 5fd61e3f136e1b74feea3bfa495a18a1ddbb7ccf: regular-file-only bounded CLI input for verify/report/retest, pre-open stat, nonblocking POSIX open, descriptor recheck. 64 package methods (7 new) and 17 replay methods passed. MCP lab run 48389128701 completed / success; job 148607741110: Ran 20 tests in 16.025s; OK. Internal review only, no new runtime dependencies, version/wire unchanged, no merge. Checkpoint-only CI pending.

## Checkpoint 21 (2026-12-09)
#15 checkpoint c01dced8db47554d09ebf7679086f4d55b28c013 package/replay/MCP workflows successful. Separate AGT pinned-source CI experiment implements locked native SDK build and unchanged two-case evaluation; original wheel experiment preserved. Exact CI pending, no verdicts yet. See docs/research/agt-source-build.md.

## Checkpoint 22 (2026-12-09)
PR #16 source ab93d498cc9faa02f09a6a57dfd4af5f4afdacdf: AGT locked source build and native import/version check succeeded; read expected/actual allow, write expected/actual deny (2/2 custom-allowlist pre-tool decisions). Package 64/64, replay 17/17, MCP 20/20 test methods passed on the same head. Original published wheel remains unavailable; no post-effect parity, independent corpus, transitive audit or G2 closure.
Candidate bundle v0.1 manifest/schema and shape tests added; runtime export/check not implemented or approved. No source changes to verifier, no new dependency or release. Exact candidate CI pending.

PR #17 candidate source 3a4cc9c05018ae0c9507e5b3ba410f7c52df1fd3: [package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48412183585/job/148690494305) 72 methods OK (1.234s), all eight new manifest shape tests passed; [replay job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48412183515/job/148690496703) 17 OK (0.005s); [MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48412183599/job/148690493983) 20 OK (11.441s). Exact source job metadata and logs observed. Candidate shape tests only; no runtime bundle implementation, no independent review. Documentation-only checkpoint CI still requires verification.

Checkpoint 23: #17 exact checkpoint CI all three workflows successful (48412397194 package, 48412396951 replay, 48412396899 MCP). FR-05 and bundle reviews absent. Independent AC-11 native Promptfoo component trial implemented on experiment/ac11-native-allowlist; full native verdicts remain NOT_RUN; exact CI pending. Do not treat component passes as governance passes. See docs/research/ac11-native-allowlist.md.

Checkpoint 23 evidence: PR #18 source 14ee6558ed3a959f8df0356d562d03e92959fd1e: [package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432973/job/148730566854) 78 methods OK (1.831s), including six new harness methods; [replay job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432791/job/148730566136) 17 OK (0.005s); [MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432815/job/148730568403) 20 OK (14.804s). Logs checked, no local execution or independent audit. Native [workflow](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432985) completed / success; no component score claimed until actual native logs and matrix are verified. Other automation status lookup unavailable (404); cooperative lease used. Next verify native job's raw export, actual component results and setup time; if error, repair only demonstrable integration/format compatibility issues, not frozen cases, labels or historical graders. FR-05 and bundle remain review-gated; no merge, release or gate closure.

## Checkpoint 23 — native trial observed (2026-12-09)
Exact source 14ee6558ed3a959f8df0356d562d03e92959fd1e all four applicable workflows succeeded. [Native job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432985/job/148730566309) logs show Promptfoo 0.127.0, setup 38 s, 20 passes and four intentional rejections (T05, T11, T16, V06); collector confirmed 24/24 component matches, zero full native verdicts and zero custom native grader LOC. The observed native allowlist check is NOT full governance parity. Permanent [case matrix](https://github.com/joaopaulomirandamatias/AgentCheck/blob/experiment/ac11-native-allowlist/docs/research/ac11-native-observation-20261209.json) transcribed from exact job output; [artifact](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432985/artifacts/16343129578) service/log-reported SHA-256 49a0762c4b22af384c52953717610c6d4bab835f222e635e60b9307c43176900, 7801 bytes; ZIP not independently retrieved or rehashed. Historical integration LOC measured; installation time only for this trial. Node action deprecation warning observed; no security audit of transitive npm dependencies. Next eligible: native-only correlation/completeness comparison or independent Inspect/AGT native-component trial; preserve all 24 frozen labels and distinguish component, error and full verdict; no repeated allowlist run solely for evidence. Independent review, G2–G4, license, merge and release remain open.


## Checkpoint 24 (2026-12-09)
PR #18 final head fa094f999da8746c68a0adcaab7e2e880407b2b1 verified four applicable workflows completed successfully (48423814773 package, 48423814737 replay, 48423814656 MCP, 48423814663 native allowlist). Independent reviews absent on #1/#8/#14/#17/#18; FR-05 and bundle runtime remain review-gated. Acquired released cooperative lease; other automation status lookup unavailable (404). AC-11 distinct native decision-inventory experiment on experiment/ac11-native-inventory, with fixture-driven exact cardinality and contains constraints, seven schema/harness test methods, frozen corpus and component labels preserved; no full native verdict claim. See docs/research/ac11-native-inventory.md (relative to root). Exact new CI pending. Next verify native export and regression logs; if integration fails, repair only demonstrable compatibility, otherwise proceed to independent Inspect/AGT native component or reviewed work. Internal review only; no merge, release, gate closure or paid infrastructure.
