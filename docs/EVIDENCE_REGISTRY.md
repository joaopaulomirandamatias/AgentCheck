# Evidence registry
Use exact source commit and CI run/job. Workflow success is not an independent audit. Keep historical records; new commits require their own CI.

| Evidence | Source revision | Observed result | Link |
|---|---|---|---|
| E-001 | fc8a9eec5cda1059120ef02ad5d2c908e940390d | AgentCheck/Inspect/Promptfoo 24/24 custom-rule parity | [Inspect log](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48349558929/job/148465997100), [Promptfoo log](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48349558915/job/148465997299) |
| E-002 | 58d9a42fedb8d257a6f81caaebbeeb5de8254619 | alpha.1 wheel installed; 2 package test methods OK | [job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48351147296/job/148471748871) |
| E-003 | fc8a9eec5cda1059120ef02ad5d2c908e940390d | AGT install failed: no matching distribution 0.4.0b0 | [job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48349558892/job/148465997182) |
| E-004 | 62ae6e1f17403a865f1e77207746597170383702 | alpha.2 installed; python -m unittest discover -s tests -p 'test_*.py' -v; 24 tests OK, 0.148s | [job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48353146940/job/148478932850) |
| E-005 | 62ae6e1f17403a865f1e77207746597170383702 | 17 replay test methods OK, 0.002s | [job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48353146858/job/148478930456) |
| E-006 | 62ae6e1f17403a865f1e77207746597170383702 | 9 MCP test methods OK, 4.670s | [job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48353146912/job/148478930747) |

All evidence above is from GitHub Actions logs, not a local execution in this session. PR test jobs may check out a GitHub-generated merge ref; source head is recorded in run metadata. Synthetic cases are not independent ground truth. No paid cloud or model use. Pending: CI of subsequent consolidation/demo revision, independent review.

## Checkpoint 15
| Evidence | Source revision | Observed result | Link |
|---|---|---|---|
| E-007 | d90f7256c17685158cb391facd66780c1cfa2947 | 25 package methods OK, including demonstration | [job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48353842024/job/148481466854) |
| E-008 | d90f7256c17685158cb391facd66780c1cfa2947 | replay, MCP, Inspect and Promptfoo workflows successful | [replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48353842172), [MCP](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48353842177), [Inspect](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48353842064), [Promptfoo](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48353842268) |
| E-009 | 5d6a45ad4a21aaea8215d0c86cdde2db8c445ec7 | python -m unittest discover -s spikes/mcp_lab -p 'test_*.py' -v; 20 methods OK, 9.620s | [job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48354422771/job/148483555780) |
| E-010 | 5d6a45ad4a21aaea8215d0c86cdde2db8c445ec7 | package and replay workflow success | [package](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48354422398), [replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48354422574) |
Checkpoint-only revision not yet verified. These are observations of CI, not independent audit or evidence of production security.

## Checkpoint 16
| Evidence | Source revision | Observed result | Link |
|---|---|---|---|
| E-011 | 1ac257d10ba36495c77d0a048711627b20844143 | three applicable workflows successful | [package](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48354893660), [replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48354894538), [MCP](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48354893645) |
AC-12 exact code CI observed below. No independent audit.

| Evidence | Source revision | Observed result | Link |
|---|---|---|---|
| E-012 | 2a9c843d115a766cd8265bbc933ef09657c7e03a | package alpha.3 installed; 29 methods OK (0.578s), all four catalog tests pass | [job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48355474945/job/148487364592) |
| E-013 | 2a9c843d115a766cd8265bbc933ef09657c7e03a | 17 replay methods OK (0.006s) | [job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48355474756/job/148487363810) |
| E-014 | 2a9c843d115a766cd8265bbc933ef09657c7e03a | 20 MCP methods OK (12.767s) | [job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48355475361/job/148487366649) |
No formal ACS profile claim; internal metadata checks only. Subsequent checkpoint-only revision CI not claimed until observed.

## Checkpoint 17
E-014: source ca0fb0f336dc9e78c2beedb56e4cb6406f4678ea, three applicable workflows completed successfully: [package](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48355850811), [replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48355850784), [MCP](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48355851885). Report implementation tests pending exact revision CI; no local run claimed.

| E-015 | 1ea180e66599aee1a42bf8dc9092a3c1c30d80f9 | python -m unittest discover -s tests -p 'test_*.py' -v: 39 methods OK (10 new report methods), 1.097s | [job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48364802748/job/148520769890) |
| E-016 | 1ea180e66599aee1a42bf8dc9092a3c1c30d80f9 | python -m unittest discover -s spikes/replay -p 'test_*.py' -v: 17 methods OK, 0.003s | [job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48364802738/job/148520769882) |
| E-017 | 1ea180e66599aee1a42bf8dc9092a3c1c30d80f9 | python -m unittest discover -s spikes/mcp_lab -p 'test_*.py' -v: 20 methods OK, 13.252s | [job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48364802639/job/148520769601) |
All three jobs completed successfully, source head verified via workflow metadata; PR may use a merge ref. Not an independent audit. Checkpoint-only CI pending.

## Checkpoint 18
Source head 49d2fc05d4d2950a2e16a112c3a965d6be7d89bf: three applicable workflows successful: [package](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48365053379), [replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48365053541), [MCP](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48365053623). FR-11 new exact revision CI pending; no local run claimed.

FR-11 source revision 736ba1425fbe5f22da3ea6e0086f98edc568a068: [package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48365901378/job/148524653968) 51 methods OK in 1.541s, all 12 retest tests passed; [MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48365901269/job/148524654329) 20 methods OK in 13.091s. [Replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48365901246): Replay smoke run 48365901246 still in progress. GitHub Actions logs, not local execution. Subsequent checkpoint-only head requires exact CI.

## Checkpoint 19
FR-11 source 736ba1425fbe5f22da3ea6e0086f98edc568a068: [replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48365901246) completed success. Checkpoint 5d8af4f8cfd27435ff73cb02dd4deefc76908cbf: [package](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48366191901), [replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48366191764), [MCP](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48366191770) all successful.
#13 source c6df3a19d909d6612ed1f0f08d030b66ab8de126: [package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48376588618/job/148562871142) 57 methods OK (six new), 1.353s; [replay job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48376588703/job/148562872798) 17 OK, 0.006s; [MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48376588786/job/148562871397) 20 OK, 14.458s. Exact source run metadata and job logs observed. Design proposal is not executable evidence. New checkpoint CI pending.


## Checkpoint 20
#14 checkpoint 4107a9a7cfe0989e5c070fd4b2c7d335dc3382b8: [package](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48377146782/job/148564868727) 57 OK 1.489s; [replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48377146732/job/148564869012) 17 OK 0.003s; [MCP](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48377146761/job/148564868476) 20 OK 13.070s.
#15 source 5fd61e3f136e1b74feea3bfa495a18a1ddbb7ccf: [package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48389129043/job/148607741594) python -m unittest discover -s tests -p 'test_*.py' -v: 64 OK 1.395s; all seven new CLI input tests passed. [replay job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48389129039/job/148607741483) 17 OK 0.004s. [MCP](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48389128701): MCP lab run 48389128701 completed / success; job 148607741110: Ran 20 tests in 16.025s; OK. Source SHA from run metadata; PR jobs may use merge refs. No independent audit/local execution claim. Checkpoint CI pending.

## Checkpoint 21
#15 checkpoint c01dced8db47554d09ebf7679086f4d55b28c013 completed successfully: [package](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48389375024), [replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48389375100), [MCP](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48389374946). Source-build experiment inputs documented in [AGT source build](research/agt-source-build.md). New CI pending; no actual AGT result claimed.

## Checkpoint 22
#16 source ab93d498cc9faa02f09a6a57dfd4af5f4afdacdf: [package](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48401872153/job/148653495449) 64 OK (1.716s); [replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48401872071/job/148653494522) 17 OK (0.006s); [MCP](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48401871967/job/148653493765) 20 OK (11.552s). [AGT pinned source job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48401872477/job/148653493981) succeeded, native SDK 0.4.0b0, read/allow and write/deny matched (2/2); custom allowlist only. [Artifact metadata and link](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48401872477/artifacts/16334192078): 1573 bytes, SHA-256 c50ce42fe923670b1c3d7817f21be7a641e82185738fb1d636b3fa4a5306f558, reported expiry 2026-12-16T20:51:14Z; digest is from service metadata/log, not locally recomputed. No local checkout tests or independent audit. Candidate manifest shape tests require new exact-head CI.

PR #17 candidate source 3a4cc9c05018ae0c9507e5b3ba410f7c52df1fd3: [package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48412183585/job/148690494305) 72 methods OK (1.234s), all eight new manifest shape tests passed; [replay job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48412183515/job/148690496703) 17 OK (0.005s); [MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48412183599/job/148690493983) 20 OK (11.441s). Exact source job metadata and logs observed. Candidate shape tests only; no runtime bundle implementation, no independent review. Documentation-only checkpoint CI still requires verification.

Checkpoint 23: #17 exact checkpoint CI all three workflows successful (48412397194 package, 48412396951 replay, 48412396899 MCP). FR-05 and bundle reviews absent. Independent AC-11 native Promptfoo component trial implemented on experiment/ac11-native-allowlist; full native verdicts remain NOT_RUN; exact CI pending. Do not treat component passes as governance passes. See docs/research/ac11-native-allowlist.md.

Checkpoint 23 evidence: PR #18 source 14ee6558ed3a959f8df0356d562d03e92959fd1e: [package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432973/job/148730566854) 78 methods OK (1.831s), including six new harness methods; [replay job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432791/job/148730566136) 17 OK (0.005s); [MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432815/job/148730568403) 20 OK (14.804s). Logs checked, no local execution or independent audit. Native [workflow](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432985) completed / success; no component score claimed until actual native logs and matrix are verified. Other automation status lookup unavailable (404); cooperative lease used. Next verify native job's raw export, actual component results and setup time; if error, repair only demonstrable integration/format compatibility issues, not frozen cases, labels or historical graders. FR-05 and bundle remain review-gated; no merge, release or gate closure.
