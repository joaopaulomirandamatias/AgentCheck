# Engineering guidance
AgentCheck is local-first governance regression testing, not a general autonomous pentest platform. Implement only reviewed specs. Read docs/README.md, requirements, threat model and ADRs before coding. No arbitrary external targets, no production side effects, no host Docker socket, no secrets in traces. Unknown execution evidence is inconclusive. Preserve separation from private projects. Do not claim tests ran without exact command/results and SHA. Update documentation and tests in each PR.

## Current priority
Read docs/development/current-baseline.md before changing code. Work on G0 / issue #2 first. No generic runner, dashboard, paid cloud or private-source import. Prefer native competitor adapters if parity evidence supports it. Report known violations even when other evidence is incomplete. Never confuse an empty trace with verified absence of effects.
