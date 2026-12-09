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
