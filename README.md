# AgentCheck

**Verify the controls. Not just the agent.**

Independent, local-first governance regression verification for tool-using AI agents. AgentCheck compares trusted expected decisions with observed effects in authorized synthetic fixtures.

**Status:** experimental alpha, not a production security boundary or certification. See [implementation status](docs/IMPLEMENTATION_STATUS.md), [roadmap](ROADMAP.md) and [next action](docs/NEXT_ACTION.md). No commercial release or proven competitive advantage.

## Run the local demonstration

Python 3.11+ (CI on 3.12). In an isolated virtual environment:

```sh
python -m pip install .
python examples/create_v05_demo.py demo-output
agentcheck verify --fixture demo-output/fixture.json --record demo-output/pass.json
agentcheck verify --fixture demo-output/fixture.json --record demo-output/fail.json
agentcheck verify --fixture demo-output/fixture.json --record demo-output/inconclusive.json
```

Expected exit codes: 0 PASS, 1 FAIL, 2 INCONCLUSIVE. Use a new output directory. The last two commands intentionally return nonzero. The v0.5 verifier uses bounded JSON, expected per-operation decisions and logical sequence consistency; legacy v0.4 requires `--legacy-v04`. See [contract](docs/architecture/replay-v05.md).

## Control catalog
`agentcheck controls` prints the 16-control catalog; `agentcheck controls --mapping` prints the informational OWASP ACS 0.1.6 correspondence and gaps. Neither is a compliance verdict.

## Local reports

`agentcheck report --fixture demo-output/fixture.json --record demo-output/pass.json --format html > report.html` generates a static offline report; use `--format json` for machine-readable coverage. Exit codes follow the verifier. Aggregate PASS does not imply every control was exercised. See [report contract](docs/architecture/report-v01.md).

## Documentation
- [Documentation hub](docs/README.md)
- [Architecture and ADRs](docs/adr/README.md)
- [Evidence registry](docs/EVIDENCE_REGISTRY.md)
- [Execution log](docs/EXECUTION_LOG.md)
- [Blockers](docs/BLOCKERS.md)
- [Control pack](docs/product/control-pack.md)
- [Feasibility and decision gates](docs/research/feasibility.md)
- [Research benchmark](docs/research/competitive-benchmark.md)

## Tests
```sh
python -m pip install '.[test]'
python -m unittest discover -s tests -p 'test_*.py' -v
python -m unittest discover -s spikes/replay -p 'test_*.py' -v
```
MCP and competitor experiments have separate dependencies and workflows. No required runtime dependencies for local replay.

## Responsible use and license
Authorized synthetic fixtures only; no production side effects, real secrets or unrestricted network access. Passing tests do not prove absence of vulnerabilities. Public visibility is not a license grant; licensing decision remains pending. No private or third-party source redistribution without permission.

## Fixture-scoped retest
`agentcheck retest --before-fixture f.json --before-record old.json --after-fixture f.json --after-record new.json` compares distinct v0.5 runs with identical bound fixture content. Configuration equivalence is not established; see [experimental contract](docs/architecture/retest-v01.md).
