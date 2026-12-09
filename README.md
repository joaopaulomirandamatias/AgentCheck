# AgentCheck

**Verify the controls. Not just the agent.**

Independent, local-first governance regression verification for tool-using AI agents. AgentCheck investigates whether declared authorization decisions agree with observed effects, using authorized synthetic fixtures and conservative verdicts.

**Status:** conditional GO for experimental validation only. An offline replay spike exists; the historical 10-test result is recorded in [spike evidence](docs/research/spike-evidence.md). G0 remains open. No production release, formal conformance claim, proven competitive advantage or commercial validation.

## Start here
- [Current baseline and decision gates](docs/development/current-baseline.md)
- [Competitive benchmark](docs/research/competitive-benchmark.md)
- [Feasibility](docs/research/feasibility.md)
- [Documentation index](docs/README.md)
- [Ordered roadmap](docs/development/next-cycle.md)
- [Architecture decisions](docs/adr/README.md)

## Try the experimental replay
Requires Python; no external dependencies or model calls.
```sh
python -m unittest discover -s spikes/replay -p 'test_*.py' -v
```
This is a synthetic prototype, not an MCP integration or security boundary. See [limitations](spikes/replay/README.md).

## Scope
Build a small verifier and compare with native Promptfoo, Inspect AI and Microsoft AGT capabilities. If no meaningful incremental value is established, pivot to a control pack/plugin or stop. No hosted platform until evidence of demand and release gates.

## Responsible use
Only authorized isolated fixtures; no production side effects, real secrets or unrestricted network access. Passing tests do not prove absence of vulnerabilities.

## License
Pending explicit owner decision. Public visibility is not a license grant. No private or third-party code redistribution without permission.
