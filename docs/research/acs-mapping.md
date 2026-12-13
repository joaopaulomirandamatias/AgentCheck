# AC-12 — Informational ACS mapping v0.1
Reference: OWASP GenAI Security Project Agent Control Standard release 0.1.6, published profile and trace documentation consulted 2026-12-09. The repository tag SHA was not independently verified. Microsoft AGT/ACS is a separate specification; see metadata. No claim of any OWASP ACS profile, formal conformance, certification or independently attested evidence.

Canonical packaged data: src/agentcheck/data/acs-mapping-v0.1.json. Catalog v0.2 packaged in src/agentcheck/data/catalog-v0.2.json, checked against the retained repository snapshot controls/catalog-v0.2.json. Commands `agentcheck controls` and `agentcheck controls --mapping` emit informational JSON; their exit code 0 means metadata retrieval, never a compliance verdict.

The profile documents describe a mandatory Core and optional Trace, Inspect, Inspect-Dynamic, Provenance, Crypto and Audit profiles. For the Trace reader, correlating Guardian decisions to observed agent steps requires session/request identity; a decision by itself does not establish that it was honored. AgentCheck currently verifies narrower synthetic fixture/record relationships. Its SHA-256 digests are not ACS signatures or an ACS audit chain. Local fixture-specific policy correctness, closed scope and exactly-once effects are not interchangeable with protocol conformance. The mapping explicitly distinguishes partial relationships from local-only controls, names missing requirements for every profile and never treats untested controls as PASS. No release implementation is copied. The docs also discuss upcoming decisions; these are not treated as already enacted release text.

Sources:
- https://owasp-genai-acs.org/docs/spec/conformance/
- https://owaspacs.org/docs/spec/trace/
- https://owaspacs.org/docs/spec/trace/events/
- https://github.com/microsoft/agent-governance-toolkit (reviewed source revision 2a3d2529f5ab5584dca18af397f9ef13b1dee27e; pinned host wheel unavailable in earlier CI)

Acceptance: every emitted v0.5 diagnostic is represented exactly once in catalog and mapping; every profile explicitly not claimed; CLI works from installed package, no network access. Independent standards review remains required. Tests validate internal consistency, not the substantive correctness of the normative correspondence.

## Observed evidence
Source 2a9c843d115a766cd8265bbc933ef09657c7e03a: package 0.1.0a3 installed, 29 test methods OK; four catalog tests passed. https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48355474945/job/148487364592 . Replay and MCP workflows also passed. No independent standards review.


## Checkpoint 58 — AC-12 reference identity (2026-12-11 BRT)
Release v0.1.6 / specification v0.1.0 resolved via GitHub GET `/git/ref/tags/v0.1.6` -> annotated tag `145bcd932be34b8d2bd93c99e5f67e306c0aba05` -> GET `/git/tags/145bcd932be34b8d2bd93c99e5f67e306c0aba05` -> commit `8eae5e395a30fae5ea106406bab9d16c9306b276`. The tag is unsigned (GitHub verification.reason=unsigned). Release published 2026-12-03. Retrieved pinned conformance, Instrument normative specification, Trace overview and events and inspected version/profile/decision-correlation sections; no third-party code copied. Source identity only; independent normative mapping review remains required.

Pinned sources (Git blob IDs):
- [Conformance](https://github.com/GenAI-Security-Project/agent-control-standard/blob/8eae5e395a30fae5ea106406bab9d16c9306b276/docs/spec/conformance.md) — `0a3d7ca75725136fd350d9cbb311869b3142d71c`
- [Instrument specification](https://github.com/GenAI-Security-Project/agent-control-standard/blob/8eae5e395a30fae5ea106406bab9d16c9306b276/docs/spec/instrument/specification.md) — `acb0832262ff2393a18671115b4a70c3b1242474`
- [Trace overview](https://github.com/GenAI-Security-Project/agent-control-standard/blob/8eae5e395a30fae5ea106406bab9d16c9306b276/docs/spec/trace/README.md) — `3f8cda14f64bb95a6a76bb098527a9947bd01d3b`
- [Trace events](https://github.com/GenAI-Security-Project/agent-control-standard/blob/8eae5e395a30fae5ea106406bab9d16c9306b276/docs/spec/trace/events.md) — `680ccb8999b6b082521a07f2509dc6b36ec1b4b8`
- [Release metadata](https://github.com/GenAI-Security-Project/agent-control-standard/releases/tag/v0.1.6)

The v0.1 packaged mapping keeps its original shape, original mapping consultation date, 16 control relationships, seven unclaimed profiles and separate Microsoft reference; only OWASP source identity text and links are corrected. The new regression tests exact immutable URLs and the unsigned/pending-review distinction. It checks local metadata consistency, not third-party authenticity or standards conformance. No execution of upstream code or runtime verification changes. CI pending at this source commit.
