# AgentCheck

**Don't just trust your agents. Verify them.**

AgentCheck is a proposed local-first governance regression testing toolkit for AI agents using tools and MCP. It evaluates observable execution against declared policies in authorized, isolated test environments.

**Status:** documentation/design only; no executable release, certification or proven security coverage yet.

## Documentation
Start with [documentation index](docs/README.md), [product requirements](docs/product/requirements.md), [architecture](docs/architecture/system.md) and [ADRs](docs/adr/README.md).

## MVP
Local CLI, versioned policy and scenario contracts, one instrumented agent adapter, simulated MCP tools, deterministic assertions, evidence bundles, HTML/JSON reports and CI exit codes. Hosted reporting is a later gate.

## Responsible use
Only test systems you own or have explicit authorization to test. No production side effects, real secrets or unrestricted network access. A passing suite is not proof of absence of vulnerabilities.

## License
No license grant is implied by public visibility. Licensing decision pending owner approval; do not redistribute third-party or private project code without permission.
