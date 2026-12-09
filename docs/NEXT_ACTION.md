# Next action — checkpoint 17 (verified code)
Resume from latest open draft PR #11 feat/fr08-local-report -> #10 -> #9 -> #8 -> #1. Check live head and lease. Verify latest checkpoint-only CI; FR-08 source 1ea180e66599aee1a42bf8dc9092a3c1c30d80f9 passed 39 package, 17 replay, 20 MCP methods. Next eligible local slice: FR-05 approval/argument-binding versioned contract and deterministic tests; preserve v0.5 explicitly and avoid claiming production authorization or full lifecycle. If specification is not ready, work on stable evidence/retest bundle FR-08/11 with reviewed contract. AGT pinned source-build investigation remains separate. Independent reviews, license/merge/release and G2–G4 remain open. Update continuity files and release own lease.

## Checkpoint 18 superseding next action
Recover feat/fr11-retest child of #11; verify live PR and exact CI; inspect logs, correct failures, then record evidence. Next: propose explicit versioned FR-05 approval/argument contract with missing/late/reused approval and mismatch semantics, preserving v0.5; review before implementation. Stable evidence bundle/configuration equivalence and per-finding lineage remain open.

PR #12 source CI: package and MCP verified; Replay smoke run 48365901246 still in progress. Verify the live checkpoint-only head before new work. Next: versioned FR-05 approval/argument design, with independent review of semantics, or independent eligible work if review blocked.

## Checkpoint 19 superseding next action
Recover docs/fr05-approval-contract child of #13; verify live PR/head and exact applicable CI. #13 source CI all green. FR-05 candidate spec and ADR-0017 now exist; wait for recorded independent review of binding, sequencing, missing evidence and diagnostics before implementing v0.6. If review unavailable, select independent eligible work (e.g. stable evidence bundle design/review or reproducible AGT source-build investigation, no silent downgrade). Preserve v0.5, no merge/release or gate closure.


## Checkpoint 20 superseding next action
Recover #15 fix/ac09-bounded-file-input, check exact source/checkpoint CI and lease. Confirm no regression from CLI regular-file hardening. If CI green, investigate reproducible AGT source build using verified exact upstream revision and license/dependency compatibility (no downgrade, no unreviewed execution); if blocked, prepare stable evidence bundle design and review aligned with FR-08/10/11. Do not implement v0.6 until independent FR-05 semantics review exists. Continue eligible corrections in AC-09 only when supported by contract and evidence.

## Checkpoint 21 superseding next action
Recover experiment/ac11-agt-pinned-source child of #15. Inspect exact CI build/evaluation logs. If failed, identify stage and fix only verified build compatibility issues; no classifier changes to force parity. If external registry/build blocker persists, record it and move to stable evidence bundle design under FR-08/10/11. FR-05 independent review remains prerequisite. Do not merge or close G2.

## Checkpoint 22 superseding next action
Recover docs/fr08-evidence-bundle-contract child of #16; verify exact-head applicable CI and independent review of the candidate bundle contract (filesystem publication, stored verdict separation, privacy, retest cross-artifact consistency). AGT source feasibility verified; do not rebuild solely to confirm the same cases. Next AC-11 independent eligible slice: frozen native-only case support matrix with explicit unsupported/error cases, setup/LOC evidence and no retroactive classifier tuning. FR-05 v0.6 and bundle runtime remain review-gated. No merge, release or G2 closure.

Candidate shape tests and all three applicable workflows verified on source 3a4cc9c05018ae0c9507e5b3ba410f7c52df1fd3; verify subsequent documentation-only CI. Continue independent AC-11 support matrix or review-driven work, not unapproved runtime contracts.

Checkpoint 23: #17 exact checkpoint CI all three workflows successful (48412397194 package, 48412396951 replay, 48412396899 MCP). FR-05 and bundle reviews absent. Independent AC-11 native Promptfoo component trial implemented on experiment/ac11-native-allowlist; full native verdicts remain NOT_RUN; exact CI pending. Do not treat component passes as governance passes. See docs/research/ac11-native-allowlist.md.
