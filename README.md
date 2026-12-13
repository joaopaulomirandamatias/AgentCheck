# AgentCheck

**Verify the controls. Not just the agent.**

Independent, local-first governance regression verification for tool-using AI agents. AgentCheck compares trusted expected decisions with observed effects in authorized synthetic fixtures.

**Status:** experimental alpha, not a production security boundary or certification. See [current status](STATUS.md). No commercial release or proven competitive advantage.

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
- [Current status](STATUS.md)
- [Control pack](docs/product/control-pack.md)
- [Feasibility and decision gates](docs/research/feasibility.md)
- [Research benchmark](docs/research/competitive-benchmark.md)

## Tests
```sh
python -m pip install '.[test]'
python -m unittest discover -s tests -p 'test_*.py' -v
python -m unittest discover -s spikes/replay -p 'test_*.py' -v
python -m pip install -r spikes/mcp_lab/requirements.txt
python -m unittest discover -s spikes/mcp_lab -p 'test_*.py' -v
```
Install the package before running `tests/`: several tests invoke the `agentcheck` CLI in a subprocess and fail against an uninstalled checkout. The MCP lab needs its own pinned dependency; local replay has no runtime dependencies. Competitor (AC-11) experiments are archived at tag `archive/stack-2026-12-13`.

## Responsible use and license
Authorized synthetic fixtures only; no production side effects, real secrets or unrestricted network access. Passing tests do not prove absence of vulnerabilities. Public visibility is not a license grant; licensing decision remains pending. No private or third-party source redistribution without permission.

## Fixture-scoped retest
`agentcheck retest --before-fixture f.json --before-record old.json --after-fixture f.json --after-record new.json` compares distinct v0.5 runs with identical bound fixture content. Configuration equivalence is not established; see [experimental contract](docs/architecture/retest-v01.md).
