# AC-11: pinned AGT source-build experiment (checkpoint 21)
Status: proposed experiment, CI pending. Do not interpret an install failure as inability of the competitor to enforce policy.

## Reviewed inputs
Exact upstream commit: [2a3d2529f5ab5584dca18af397f9ef13b1dee27e](https://github.com/microsoft/agent-governance-toolkit/tree/2a3d2529f5ab5584dca18af397f9ef13b1dee27e).
- Python SDK package agent-control-specification 0.4.0b0; native Rust binding; maturin 1.8.7.
- Workspace Cargo.lock exists; core pins engine agent-control-spec =0.4.0-alpha.4; Rust SDK pins agent-hooks-sdk =0.1.0-alpha.5. Standalone engine package is not a substitute for host SDK.
- Root and SDK LICENSE are MIT. No upstream source vendored or redistributed; transitive license/security inventory not complete.
- Upstream release script pins Rust 1.89.0 and uses maturin --locked and hashed release-tools requirements. Upstream release script requires Docker; this experiment deliberately does not use it. Runner-local Linux wheel only, not a manylinux release artifact.

## Experiment
Separate PR workflow `.github/workflows/agt-source-benchmark.yml` preserves the original published-wheel workflow and original two-case evaluator without modifying labels or silently downgrading. Full upstream commit checkout, no persisted checkout credentials, read-only repository permissions, no secrets, pinned checkout/setup actions (from upstream policy-engine CI), hashed build-tool requirements, Cargo locked, explicit PyYAML 6.0.3 binary dependency, 25-minute job limit and 60-second evaluation deadline. Captures revision, input digests, rust version, wheel digest, dependency versions and decision results. No wheel upload or publication. Build accesses normal package registries; synthetic evaluator has no external target or model calls. Internal source/manifest review only; no full transitive audit or isolated network sandbox. PyYAML binary not hash-pinned; OS image, Python patch and runner environment can change, so this is repeatable pinned-input feasibility, not byte-identical reproducibility.

## Acceptance
1. Exact upstream SHA, Cargo locked build, SDK version 0.4.0b0 and native import verified.
2. Original read/allow and write/deny expected values both match actual values in CI, without mocked native runtime or changed classifier.
3. Report actual CI failure stage if not successful; no parity score across the 24 post-effect scenarios and no G2 closure. Source build does not resolve missing registry wheel. Do not claim product readiness.

## Observed outcome — 2026-12-09
PR #16 source ab93d498cc9faa02f09a6a57dfd4af5f4afdacdf: AGT locked source build and native import/version check succeeded; read expected/actual allow, write expected/actual deny (2/2 custom-allowlist pre-tool decisions). Package 64/64, replay 17/17, MCP 20/20 test methods passed on the same head. Original published wheel remains unavailable; no post-effect parity, independent corpus, transitive audit or G2 closure.
Exact [source job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48401872477/job/148653493981), GitHub runner Python 3.12.16, Rust 1.89.0, wheel agent_control_specification-0.4.0b0-cp311-abi3-linux_x86_64.whl. Artifact ID 16334192078, service-reported SHA-256 c50ce42fe923670b1c3d7817f21be7a641e82185738fb1d636b3fa4a5306f558, 1573 bytes; [artifact](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48401872477/artifacts/16334192078) expires 2026-12-16 according to metadata. ZIP not downloaded or rehashed here. Decision evaluator unchanged; no native-only score (custom Python allowlist), no 24-case post-effect score, no independent validation. This supersedes the pending status above for this exact head only.
