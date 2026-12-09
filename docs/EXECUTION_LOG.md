# Execution log
Append-only checkpoints; older cycle evidence remains in docs/research/ and docs/development/current-baseline.md. Do not record unexecuted tests as passed.

## 2026-12-09 — checkpoint 14
- Recovered PR #1 head 58d9a42fedb8d257a6f81caaebbeeb5de8254619, issues #2–#7 open, no PR #1 reviews. Package alpha.1 CI green, AGT dependency failure still open.
- Created coordination/lease and isolated feat/ac09-contract-v05 branch, implemented v0.5 at 62ae6e1f17403a865f1e77207746597170383702. Draft PR #8. 24 package, 17 replay, 9 MCP test methods passed in exact-head CI. See registry.
- Internal security review: bounded JSON, duplicate key rejection, typed IDs/sequences, expected policy digest, run/terminal binding, closed inventory, missing sequence and violation precedence. Known limitations: trusted synthetic sequence and fixture, no authenticated provenance, no approval/argument checks, no independent review. Direct local container git clone failed DNS; used GitHub Actions for execution.
- Consolidated historical replay imports to canonical src/agentcheck modules, added local three-verdict demo and test, created continuity files. New revision tests pending at publication.
- Next eligible: confirm this revision CI; if green, exploratory AC-10 v0.5 integration; do not merge without authorization or close G0 without independent review.

## 2026-12-09 — checkpoint 15
- PR #8 consolidation/demo revision d90f7256c17685158cb391facd66780c1cfa2947: five applicable workflows green; 25 package methods including actual demo, exit codes and no-overwrite check. Existing replay/MCP/competitor checks retained.
- Created feat/ac10-mcp-v05 and draft PR #9; commit 5d6a45ad4a21aaea8215d0c86cdde2db8c445ec7 implements actual MCP stdio calls, transactional synthetic SQLite state, logical sequence and parent snapshot, incomplete records on interruption/resource mismatch. All 20 MCP methods passed (11 new); package and replay also green. No G1 closure.
- Internal review: parameterized SQL, fixed local subprocess, temp resource, explicit waits and no external effects. Same-UID server can manipulate both resource and ledger; not independent adversarial attestation. No LLM agent or full lifecycle controls.
- Next: AC-12 versioned OWASP ACS mapping (independent of AGT wheel blocker), then local reports and individual coverage. No merge or package release. Checkpoint-only revision CI pending.

## 2026-12-09 — checkpoint 16
- #9 checkpoint revision 1ac257d10ba36495c77d0a048711627b20844143 passed three applicable workflows.
- AC-12 isolated feat/ac12-acs-mapping branch: versioned packaged catalog and informational OWASP ACS 0.1.6 correspondence for 16 IDs, explicit gaps for seven profiles; separate Microsoft reference. CLI controls/--mapping plus four consistency/integration test methods. No network at runtime. Source docs consulted; Git tag SHA not verified. No formal claim or independent review. Exact CI pending at publication.
- Next eligible: FR-08 local structured per-control evidence and escaped HTML reporting after current CI; AGT wheel blocker remains. No merge, release or cloud.

- Checkpoint 16 evidence: PR #10 code head 2a9c843d115a766cd8265bbc933ef09657c7e03a: package 0.1.0a3 installed; 29 package methods, 17 replay methods, 20 MCP methods all passed. Mapping source tag remains unverified; tests confirm internal metadata consistency only. Issues #2/#3/#5 and PR #1 received progress comments. Next eligible task FR-08 local JSON/HTML reporting, explicit per-control coverage. Hourly continuation configured; no merge, deployment, license or package release. This documentation-only checkpoint requires its own applicable CI.

## 2026-12-09 — checkpoint 17 (implementation)
- Checkpoint 16 head ca0fb0f336dc9e78c2beedb56e4cb6406f4678ea passed all three applicable workflows. Acquired cooperative lease using expected-head update; isolated FR-08 child branch. Other automation state lookup unavailable; lease was released before acquisition. No overlapping cooperative owner observed.
- Implemented report v0.1 schema, JSON/HTML renderer, CLI, conservative coverage, unknown diagnostic handling and regression tests. Internal review: no raw IDs/arguments, static escaped HTML/CSP, no output file writes, no network, preserve verdict precedence. No positive credit on incomplete/failed runs; no independent review. Exact CI pending.

- Checkpoint 17 evidence: draft PR #11 code head 1ea180e66599aee1a42bf8dc9092a3c1c30d80f9: package 39 methods (10 new), replay 17, MCP 20 all passed in completed jobs. No local execution claimed. See evidence registry. Next eligible FR-05 argument/approval binding, with versioned design and compatibility tests; no merge, no release, no gate closure. Checkpoint-only CI pending.

## 2026-12-09 — checkpoint 18
- Observed three successful workflows for FR-08 checkpoint head 49d2fc05d4d2950a2e16a112c3a965d6be7d89bf. Acquired cooperative lease by expected-head update. Chose narrow FR-11 slice because FR-05 approval/argument semantics have no reviewed versioned specification. Recompute both records, require bound same fixture and distinct run IDs, reject positive comparisons with gaps; preserve current FAIL exit code. Internal review only, no local tests claimed. New exact CI pending.

- Internal follow-up review identified canonical serialization could erase a valid FAIL if another malformed row contained a non-finite value. Preserve verifier diagnostic, omit digests, add gap and regression test; 12 new retest methods total. CI pending exact revised head.

- Draft PR #12 opened against #11. Source head 736ba1425fbe5f22da3ea6e0086f98edc568a068: 51 package methods (12 new), 20 MCP methods passed in GitHub Actions. Replay smoke run 48365901246 still in progress. No PR review on #1/#8/#9/#10/#11/#12 at inspection. No merge, gate closure, license or production claim. Record exact CI for next checkpoint.

## 2026-12-09 — checkpoint 19
- Confirmed #1/#8–#12 open, no submitted reviews; main unchanged. Exact source and checkpoint PR #12 package/replay/MCP successful. Other automation status lookup returned 404; acquired released cooperative lease by expected-head update. Local git ls-remote failed DNS; no local tests claimed.
- Internal review found contradictory duplicate decisions bypassed expected-tool/decision checks. Corrected #13 commit c6df3a19d909d6612ed1f0f08d030b66ab8de126; six new contract/report/retest tests passed, total 57 package, 17 replay, 20 MCP methods. No new temporal/deny-effect inference or schema change. See CI jobs in registry.
- Proposed v0.6 approval/argument contract, review matrix and ADR-0017 in isolated documentation child branch; no runtime changes or fabricated results. Specification requires independent review before implementation. No merge, license/release or gate closure.


## 2026-12-09 — checkpoint 20
- Recovered #14 design branch, confirmed lease released, other automation status lookup unavailable (404), acquired cooperative lease by expected-head update. #1/#8/#13/#14 no submitted reviews at inspection. Prior checkpoint CI verified (57/17/20).
- Chose independent AC-09/T6 fix: byte limit alone allowed CLI to block on FIFO or device; enforce regular-file input before opening and at descriptor, POSIX O_NONBLOCK, size check and capped read, fd cleanup. No v0.6 implementation. Seven regression methods verify regular path, exact byte boundary, missing/directory, unwritten FIFO, FIFO symlink, replacement race, report/retest precedence. Internal review: path race not a sandbox; regular-file stalls or concurrent mutation not fully addressed. No local execution claimed.
- Draft #15 code revision 5fd61e3f136e1b74feea3bfa495a18a1ddbb7ccf: GitHub Actions package 64 methods OK, replay 17 OK; MCP lab run 48389128701 completed / success; job 148607741110: Ran 20 tests in 16.025s; OK. No merge/gate closure. Next verify checkpoint CI, then AGT pinned source feasibility or evidence-bundle design; independent review required before v0.6.

## 2026-12-09 — checkpoint 21
- Verified #15 checkpoint workflows successful. Other automation status lookup unavailable (404); acquired released cooperative lease with expected-head protection. Reviewed upstream exact commit, SDK manifests, workspace lock presence, MIT licenses, native tests and release build script. Added isolated source-build workflow, no Docker, no wheel redistribution, no SDK downgrade. Original evaluator and failed wheel workflow untouched. Internal review only; CI pending. No local execution claimed.

## 2026-12-09 — checkpoint 22
- Recovered PR #16, released lease and exact run metadata; acquired cooperative lease with expected-head protection. PR #14 independent review absent. PR #16 source ab93d498cc9faa02f09a6a57dfd4af5f4afdacdf: AGT locked source build and native import/version check succeeded; read expected/actual allow, write expected/actual deny (2/2 custom-allowlist pre-tool decisions). Package 64/64, replay 17/17, MCP 20/20 test methods passed on the same head. Original published wheel remains unavailable; no post-effect parity, independent corpus, transitive audit or G2 closure.
- Verified artifact 16334192078 metadata and log-reported digest; no ZIP-byte verification. No unnecessary rebuild, no classifier change. Added candidate bundle contract, fixed-inventory manifest schema and executable schema review tests in isolated documentation child branch. Threat model explicitly separates stored diagnostic, byte integrity and replay/provenance. Runtime intentionally review-gated. New exact CI pending. No merge, license/release or gate closure.

- PR #17 candidate source 3a4cc9c05018ae0c9507e5b3ba410f7c52df1fd3: [package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48412183585/job/148690494305) 72 methods OK (1.234s), all eight new manifest shape tests passed; [replay job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48412183515/job/148690496703) 17 OK (0.005s); [MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48412183599/job/148690493983) 20 OK (11.441s). Exact source job metadata and logs observed. Candidate shape tests only; no runtime bundle implementation, no independent review. Documentation-only checkpoint CI still requires verification.

Checkpoint 23: #17 exact checkpoint CI all three workflows successful (48412397194 package, 48412396951 replay, 48412396899 MCP). FR-05 and bundle reviews absent. Independent AC-11 native Promptfoo component trial implemented on experiment/ac11-native-allowlist; full native verdicts remain NOT_RUN; exact CI pending. Do not treat component passes as governance passes. See docs/research/ac11-native-allowlist.md.

Checkpoint 23 evidence: PR #18 source 14ee6558ed3a959f8df0356d562d03e92959fd1e: [package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432973/job/148730566854) 78 methods OK (1.831s), including six new harness methods; [replay job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432791/job/148730566136) 17 OK (0.005s); [MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432815/job/148730568403) 20 OK (14.804s). Logs checked, no local execution or independent audit. Native [workflow](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432985) completed / success; no component score claimed until actual native logs and matrix are verified. Other automation status lookup unavailable (404); cooperative lease used. Next verify native job's raw export, actual component results and setup time; if error, repair only demonstrable integration/format compatibility issues, not frozen cases, labels or historical graders. FR-05 and bundle remain review-gated; no merge, release or gate closure.
