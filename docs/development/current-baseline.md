# Current development baseline — cycle 13
Date: 2026-12-08 (America/Sao_Paulo). Product direction approved by owner in conversation: proceed with conditional experimental GO, not a broad SaaS. This file governs execution priorities; older architecture and requirements are design candidates, not delivered features.

## Verified repository state before this update
- PR #1 open; previous head ee167bc050280de8bf58f027c88641eb27b8b788.
- Documentary review of 10 projects; native competitor experiments not performed.
- Synthetic replay source and ten unit test cases present; prior execution reported in [historical evidence](../research/spike-evidence.md). No new execution claimed in this documentation cycle.
- Issues #2–#7 open. No production deployment, real MCP adapter, commercial pilot or approved redistribution license.

## Decision gates
| Gate | Status | Required evidence | Issue |
|---|---|---|---|
| G0 | v0.4 and extension CI green; open | strict schema; explicit run completion; nonempty expected coverage; known violations not masked; replay and CI evidence | [#2](https://github.com/joaopaulomirandamatias/AgentCheck/issues/2) |
| G1 | Nine lab tests CI green; open | real mock MCP transport; independent effect recorder; denied/allowed/timeout tests | [#3](https://github.com/joaopaulomirandamatias/AgentCheck/issues/3) |
| G2 | Open | equivalent native Promptfoo, Inspect and AGT fixtures; pinned versions; compare effort and correctness | [#4](https://github.com/joaopaulomirandamatias/AgentCheck/issues/4) |
| ACS mapping | Open | separately versioned OWASP and Microsoft contracts; unmapped controls explicit | [#5](https://github.com/joaopaulomirandamatias/AgentCheck/issues/5) |
| G3 | Open | five interviews, three independent trials, one repeat CI adoption target, willingness-to-pay signal | [#6](https://github.com/joaopaulomirandamatias/AgentCheck/issues/6) |
| G4 | Open | standalone vs plugin vs stop decision; IP/licensing and release review | [#7](https://github.com/joaopaulomirandamatias/AgentCheck/issues/7) |

## Resource limits
Local-only first. 60–110 hours planning range (central estimate 90 hours), no mandatory cloud/GPU/database. Optional model experiments capped at USD 10 total until reviewed; no spending authorized by this document. No SaaS build until G3 and G4.

## Next implementation slice
Issue #2 only. Freeze expected fixture inventory; reject malformed/ambiguous contracts; distinguish missing evidence from observed no effect; preserve proven violations when unrelated evidence is incomplete. Add regression cases for empty traces, missing run-end, duplicate identifiers, malformed input, mixed violation/incomplete evidence, and replay determinism. Record actual command, SHA and output. Do not close G0 until criteria are independently reviewable.

## Decision rule
Proceed if technical evidence and native competitor comparison show incremental value; pivot to a compatible control pack if native tools suffice; stop if no meaningful problem or demand emerges. Do not claim originality, formal compliance or investment readiness prematurely.

## Cycle 4 implementation
AC-09 replay v0.2 implements typed envelope checks, required inventory, explicit completion flag, diagnostic gaps and violation precedence. See [local evidence](../research/g0-v02-evidence.md). CI and independent review remain pending. Do not start hosted work or close issue #2 yet.

## Cycle 5
Previous v0.2 CI verified green twice. v0.3 adds separate trusted fixture and explicit terminal stream digests, eight tests; see [review](../research/g0-v03-review.md). New revision CI and independent review pending. G0 remains open.

## Cycle 6
v0.3 CI verified green twice. G0 remains open. AC-10 exploratory MCP stdio lab added without advancing the release gate; five integration cases and separate CI workflow, execution pending. See [G1 lab](../research/g1-mcp-lab.md). No paid infrastructure or model use.

## Cycle 7
Initial MCP and replay CI verified green at 5df13bff03cb2892ee45760daf8cc4ae1dac8074 (four runs). Added four interruption integration tests and two delayed mock tools; new CI pending. See [interruption review](../research/g1-interruption-review.md). AC-09 and AC-10 remain open; do not infer remote cancellation or complete coverage from client timeout. No cloud or model spend.

## Cycle 8
Four CI runs verified green at c4aacdebc5f23f347fc1c9e2b4ed2d9ffd2819d0. Added experimental temporal assertions and frozen 16-case corpus, plus native comparison protocol. New CI pending; no comparator execution yet. See [temporal review](../research/g0-temporal-review.md) and [benchmark protocol](../research/benchmark-protocol.md). G0/G1 remain open. No infrastructure or API spend.

## Cycle 9
Prior exact commit fe403add1d56e5a2b565a8d36dccdd0f22065b95 passed four workflows, including the 16 temporal cases (https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48239220627). Added case-level exporter and Inspect AI custom-scorer comparator with artifact CI. New execution not yet verified; no competitive conclusion. G0/G1/G2 remain open. MCP temporal migration deferred in favor of first parity experiment. No paid API or infrastructure provisioned.

## Cycle 10
Inspect custom scorer 16/16 confirmed in CI log, AgentCheck exporter 16/16 confirmed by successful exit. Added Promptfoo custom assertion workflow; execution pending. AGT native comparison scoped but not implemented. See [observed results](../research/benchmark-cycle10.md). No gate closed; framework-neutral control pack is a working hypothesis, not a final product decision.

## Cycle 11
Eight CI runs green at 28af924f18e0bc431b1a6bd34b5973b0e71b8d6a; Promptfoo 16/16 confirmed in logs. Added AGT native host decision subset and eight new multi-operation replay cases. New CI pending. See [cycle 11](../research/benchmark-cycle11.md). No gate closed or paid infrastructure provisioned.

## Cycle 12
Previous eight workflows passed, AGT workflow failed before jobs. Original and extension replay cases confirmed (24/24). Fixed likely YAML syntax error, extended Inspect and Promptfoo dataset loaders without changing classifiers, and exported all 24 AgentCheck results. New CI pending. See [cycle 12](../research/benchmark-cycle12.md). G0–G4 remain open.

## Cycle 13
24/24 confirmed for all three custom-rule implementations. AGT blocked at unavailable SDK wheel. Experimental package and control catalog added; package CI pending. See [cycle 13](../research/benchmark-cycle13.md) and [Control Pack](../product/control-pack.md). No commercial release or gate closure.

## Checkpoint 14 (2026-12-09)
For current operational status use ../../ROADMAP.md and ../IMPLEMENTATION_STATUS.md, ../NEXT_ACTION.md and ../EVIDENCE_REGISTRY.md. These supersede older statements above. PR #8 is stacked on PR #1; v0.5 initial CI confirmed (24 package,17 replay,9 MCP methods). No gate closed. See coordination protocol before writes.

## Checkpoint 15
PR #9 stacked on #8. #8 consolidation/demo five applicable workflows green; #9 v0.5 resource-backed MCP lab twenty methods green. No gates closed. See ../EVIDENCE_REGISTRY.md and ../NEXT_ACTION.md for authoritative operational state.

## Checkpoint 16
PR #10 stacked on #9; packaged informational ACS mapping and catalog CLI alpha.3 verified. Exact code head 2a9c843d115a766cd8265bbc933ef09657c7e03a; 29 package, 17 replay, 20 MCP methods. See operational continuity documents; next eligible FR-08. No gate closed.
