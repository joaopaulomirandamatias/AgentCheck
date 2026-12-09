# AgentCheck engineering coordination

## Scope and invariants
Local-first independent governance evidence verification, experimental GO under ADR-0015. Implement reviewed eligible tasks, not a generic pentest platform or new policy enforcement engine. No real target, arbitrary remote commands, host Docker socket, production side effects, raw secrets, unauthorized private code import, paid cloud, dashboard, package release or merge without explicit authorization and passing gates. Unknown execution evidence is inconclusive. Do not claim cryptographic authenticity from hashes or independent audit from self-review.

## Recovery order
1. Read the current PRs and issues, then the latest stacked development branch (not just main). At this checkpoint PR #1 is the foundation, PR #8 is the AC-09 child and PR #9 is the AC-10 child of #8; PR #10 is the AC-12 child of #9 on feat/ac12-acs-mapping. FR-08 draft PR #11 feat/fr08-local-report is stacked on #10. Follow newer eligible stacked PRs if present; never assume a stale SHA is head.
2. Read ROADMAP.md, docs/IMPLEMENTATION_STATUS.md, docs/EXECUTION_LOG.md, docs/NEXT_ACTION.md, docs/BLOCKERS.md, docs/EVIDENCE_REGISTRY.md, requirements, threat model and ADRs.
3. Read the coordination lease and follow docs/COORDINATION.md before any write. Use optimistic expected-head protection on ref changes. Do not overwrite work or take an active lease.
4. Select next eligible task; work in isolated branch, write acceptance tests, run tests and security/contract review, commit and PR, check exact-revision CI, record results and next action. Preserve failing checks; never disable tests to make CI green. If blocked, select independent eligible work.
5. Keep all seven continuity files current; record actual evidence and distinguish pending, blocked, implemented, verified and approved. Release only own lease on completion or stop.

## Current work
AC-09 v0.5 and canonical package/demo CI verified. AC-10 resource-backed MCP v0.5 CI verified (20 test methods). Independent G0/G1 review remains open; AC-12 mapping and catalog CLI CI verified; independent standards review remains open. FR-08 local reporting code CI verified; verify latest checkpoint-only CI before proceeding to FR-05 approval/argument binding. See docs/NEXT_ACTION.md. G1–G4, licensing and commercial launch remain open. Historical benchmark comparators must not be silently tuned to validation cases.

Checkpoint 18: FR-11 fixture-scoped retest branch feat/fr11-retest is a child of #11; verify live PR and exact CI. FR-05 contract specification/review remains prerequisite for version changes. Do not interpret fixture identity as runtime configuration equivalence.

PR #12 is open as draft on #11; recover its live head first. See the latest evidence registry for exact CI and remaining replay/checkpoint validation.

Checkpoint 19: draft #13 fix/v05-ambiguous-decisions corrected duplicate-decision diagnostic precedence, exact CI green. FR-05 v0.6 proposal is in docs/architecture/approval-v06-proposal.md and proposed ADR-0017, on docs/fr05-approval-contract child branch. Follow newest open child PR. Do not implement v0.6 or change default CLI until independent specification review is recorded.


Checkpoint 20: PR #15 fix/ac09-bounded-file-input is the child of #14. AC-09 CLI regular-file hardening implemented; consult evidence registry for exact CI. FR-05 v0.6 remains design-only until independent review. Next independent slice: investigate reproducible pinned AGT source build or stable evidence bundle specification within reviewed scope.

Checkpoint 21: follow isolated AC-11 pinned-source experiment child of #15; original published-wheel benchmark remains unchanged. Check exact CI and do not implement v0.6 before independent review.

Checkpoint 22: #16 pinned-source experiment verified (2/2 custom-rule decisions); see registry. Candidate FR-08/11 derived evidence bundle contract and schema review tests on docs/fr08-evidence-bundle-contract. No export/check runtime until contract review. FR-05 remains blocked by independent review; do not repeat AGT source build merely to record results.

Checkpoint 23: #17 exact checkpoint CI all three workflows successful (48412397194 package, 48412396951 replay, 48412396899 MCP). FR-05 and bundle reviews absent. Independent AC-11 native Promptfoo component trial implemented on experiment/ac11-native-allowlist; full native verdicts remain NOT_RUN; exact CI pending. Do not treat component passes as governance passes. See docs/research/ac11-native-allowlist.md.

Checkpoint 23 evidence: PR #18 source 14ee6558ed3a959f8df0356d562d03e92959fd1e: [package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432973/job/148730566854) 78 methods OK (1.831s), including six new harness methods; [replay job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432791/job/148730566136) 17 OK (0.005s); [MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432815/job/148730568403) 20 OK (14.804s). Logs checked, no local execution or independent audit. Native [workflow](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432985) completed / success; no component score claimed until actual native logs and matrix are verified. Other automation status lookup unavailable (404); cooperative lease used. Next verify native job's raw export, actual component results and setup time; if error, repair only demonstrable integration/format compatibility issues, not frozen cases, labels or historical graders. FR-05 and bundle remain review-gated; no merge, release or gate closure.
