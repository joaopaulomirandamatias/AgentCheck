# Blockers
| ID | Status | Evidence / action |
|---|---|---|
| B-01 | External dependency blocked | AGT requested agent-control-specification==0.4.0b0 unavailable on CI package index; earlier job 148465997182; do not silently downgrade or disable failing workflow. Review reproducible pinned source build separately. |
| B-02 | Human/independent review required | No PR #1 reviews at recovery; executor cannot independently audit its own changes. G0/G1 remain open. |
| B-03 | Owner authorization required | No license decision, release/publish/merge approval, or production deployment authority. |
| B-04 | Evidence required | G2 native-only and independent corpus, G3 customer discovery, G4 decision. Do not start cloud/dashboard. |
| B-05 | Tool environment limitation | Local container cannot resolve github.com; GitHub connector and Actions used. No claim of local checkout test execution. |
| B-06 | Technical limitation | Shared sequence and fixture trust in v0.5 are assumptions; hashes do not authenticate actual observations. SQLite lab observes committed state but server and resource share the same trust domain. Approval, argument binding, full agent lifecycle and independent observer isolation incomplete. |

When blocked, continue other eligible local tasks; never reinterpret a failed or skipped check as green. Do not stop scheduled execution unless owner pauses or approved scope is completed.

- AC-12: published OWASP ACS profile/trace pages identify 0.1.6; exact Git tag SHA was not verified and substantive standards mapping needs independent review. No profile claim.

Checkpoint 16: AC-12 package tests passed; source tag verification/independent standards review still open. AGT failure on foundation is not resolved by child PRs' green applicable workflows. No cloud, production or merge authority.

Checkpoint 17: other automation run status lookup returned action unavailable; cooperative lease acquisition succeeded against released head. No absolute mutual exclusion. FR-08 report is a diagnostic subset; raw evidence attribution, retest bundle and independent provenance remain incomplete. No G0/G1 closure.

FR-08 code CI verified; aggregate PASS is run-scoped, and no per-operation evidence references, signed provenance or retest bundle are provided. Independent security/standards review and AGT blocker unchanged.

Checkpoint 18: FR-05 approval/argument contract not reviewed; FR-11 fixture-scoped comparison is partial and cannot establish runtime configuration equivalence, real-world provenance, per-finding remediation or independent review. No merge or release authorization.

Checkpoint 19: other automation status lookup unavailable (404); cooperative lease used, not absolute exclusion. Local GitHub DNS still fails. FR-05 v0.6 proposal exists, but independent semantics review, diagnostic catalog and executable schemas pending before implementation. No approved production authorization model. No independent PR reviews observed #1/#8–#12.


Checkpoint 20: cooperative lease acquired; other automation status API still unavailable (404). No independent reviews on #1/#8/#13/#14. CLI FIFO/device rejection reduces T6 risk but does not guarantee bounded latency on remote filesystems or provide hostile-filesystem containment. FR-05 semantics review, AGT dependency, independent provenance, merge/license/release and commercial validation unchanged.

Checkpoint 21: source-build feasibility experiment now exists; original AGT wheel availability blocker remains. Cargo lock and upstream commit pinned; transitive audit and fully reproducible environment not established. Other automation state lookup returned 404; lease acquired cooperatively. No independent review or release authority.

Checkpoint 22: B-01 partially mitigated by exact pinned AGT native source build and 2/2 decision-only case results, not resolved for original wheel installation or full comparator. Artifact metadata/log checked; ZIP contents not independently downloaded or rehashed. Dependency provenance/transitive review open. FR-08/11 bundle filesystem safety/semantics review required; candidate schema tests are not runtime validation. Other automation status not independently verified; cooperative lease acquired. No independent approval on #14 at inspection.

Checkpoint 23: #17 exact checkpoint CI all three workflows successful (48412397194 package, 48412396951 replay, 48412396899 MCP). FR-05 and bundle reviews absent. Independent AC-11 native Promptfoo component trial implemented on experiment/ac11-native-allowlist; full native verdicts remain NOT_RUN; exact CI pending. Do not treat component passes as governance passes. See docs/research/ac11-native-allowlist.md.

Checkpoint 23 evidence: PR #18 source 14ee6558ed3a959f8df0356d562d03e92959fd1e: [package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432973/job/148730566854) 78 methods OK (1.831s), including six new harness methods; [replay job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432791/job/148730566136) 17 OK (0.005s); [MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432815/job/148730568403) 20 OK (14.804s). Logs checked, no local execution or independent audit. Native [workflow](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48423432985) completed / success; no component score claimed until actual native logs and matrix are verified. Other automation status lookup unavailable (404); cooperative lease used. Next verify native job's raw export, actual component results and setup time; if error, repair only demonstrable integration/format compatibility issues, not frozen cases, labels or historical graders. FR-05 and bundle remain review-gated; no merge, release or gate closure.
