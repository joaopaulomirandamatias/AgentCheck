# Competitive benchmark — 2026-12-08
Status: documentary review, not executed benchmark. Sources are official documentation/repository pages, reviewed on this date. Capabilities are documented claims, not validated performance. Absence of evidence is not evidence of absence.

| Project | Documented capability | Overlap / action |
|---|---|---|
| [Promptfoo](https://www.promptfoo.dev/docs/tracing/) | OTLP traces, tool sequence/input checks, grading; [coding-agent evals](https://www.promptfoo.dev/docs/red-team/coding-agents/) include protected verifiers and canaries; CLI/CI | Very high direct overlap; use as comparator, do not recreate generic runner |
| [Inspect AI](https://inspect.aisi.org.uk/) | datasets, agents, scorers, MCP, external agents, view, [sandboxes](https://inspect.aisi.org.uk/sandboxing.html) | High overlap; preferred candidate for optional execution adapter; [MIT](https://github.com/UKGovernmentBEIS/inspect_ai/blob/main/LICENSE) |
| [Microsoft AGT](https://github.com/microsoft/agent-governance-toolkit) | policy engine, audit, runtime, MCP security, compliance, chaos testing, conformance tests | Very high governance overlap; target for independent validation, not replacement; [MIT project announcement](https://commandline.microsoft.com/agent-control-specification-runtime-governance/) |
| [OWASP Agent Control Standard](https://owaspacs.org/docs/spec/conformance/) | versioned profiles, hooks, dispositions, traces, inventory, replay/signatures | Standard and reference implementations, not simply competitor; profile subset validation candidate |
| [AgentDojo](https://github.com/ethz-spylab/agentdojo-core) | simulated tools, task utility and injection success | Research baseline; defer integration until trace contracts work |
| [DeepEval](https://deepeval.com/docs/metrics-tool-correctness) | deterministic tool matching, arguments/results/order, optional LLM judgement | High overlap for tool correctness; comparator |
| [Snyk Agent Scan](https://github.com/snyk/agent-scan) | MCP/agent/skill security scanning | Complementary inventory audit; no duplicate scanner |
| [PyRIT](https://github.com/microsoft/PyRIT) | red-team framework, multi-turn tests, UI | Optional later comparator; old Azure repository archived |
| [Garak](https://github.com/NVIDIA/garak) | probes/detectors and model/application vulnerability scanning; Apache-2.0 | Not core; no duplicate probe library |
| [ARTEX](https://github.com/BaaRai/ARTEX) | autonomous penetration testing with evidence | Not a core dependency; AGPL-3.0 |

## Crucial distinctions
OWASP Agent Control Standard (release 0.1.6, instrument specification version 0.1.0) and Microsoft's Agent Control Specification are not interchangeable just because both abbreviate ACS. Microsoft [compatibility spec](https://github.com/microsoft/agent-governance-toolkit/blob/main/policy-engine/spec/SPECIFICATION.md) documents upstream engine 0.4.0-alpha.4 and distinct manifest versions. Pin contracts separately and validate adapters; do not assume interoperability. OWASP [trace spec](https://owaspacs.org/docs/spec/trace/) explicitly distinguishes self-reported telemetry from independently attested evidence. Its current docs report no ACS-Trace conformance claims for reference components. OWASP also has an interoperability initiative with AGT: this is a moving market and gap may close.
## Candidate wedge
A small offline governance regression verifier that compares declared expectations against independent mock-tool effects and correlated traces, distinguishes denied attempts from actual side effects, detects missing evidence and reports coverage by versioned control. Not a new runtime policy language, general eval framework, scanner or certification authority.
## Falsification
Implement identical paired fixtures in AgentCheck and Promptfoo/Inspect/AGT using their native mechanisms. If native config delivers the same verdict/evidence with comparable setup, prefer publishing an adapter/control pack rather than standalone engine. Evaluate setup minutes, custom LOC, false positives, false negatives, inconclusive handling, trace provenance, CI integration and cost. No unique feature or market gap confirmed yet.
## Commercial diligence
Open-source incumbents constrain pricing. Interview five teams; require three independent trials and one repeat CI adoption before hosted product. Seek evidence of willingness to pay for cross-framework control packs and audit artifacts. Enterprise competitors and current pricing still require further research.
