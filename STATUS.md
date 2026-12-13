# Status — v0.1.0a3 (experimental alpha)

Edit this file in place. Do not append checkpoint logs; history lives in git and pull requests.

## Works today
- Offline v0.5 verifier: `agentcheck verify | report | retest | controls`.
  - Bounded JSON input, exact contract shapes and deterministic precedence.
  - Exit codes: 0 PASS, 1 FAIL, 2 INCONCLUSIVE.
- Static JSON/HTML reports with per-control coverage; informational OWASP ACS 0.1.6 mapping (not a compliance claim).
- MCP lab (`spikes/mcp_lab`): real stdio MCP server with a SQLite resource observer, emitting v0.5 records.
- CI (`package`, `replay`, `mcp-lab`): SHA-pinned actions, hash-locked dependencies, reproducible wheel build.

## Not built yet (MVP P0)
- FR-01: versioned policy/suite input (`examples/agentcheck.yaml` is not read by the code).
- FR-02: authorized target and run scope.
- FR-03/04: `agentcheck run` driving a reference agent against the mock MCP server and writing a v0.5 record.

## Proposed, awaiting review
- FR-05 approval/argument binding v0.6 ([ADR-0017](docs/adr/0017-approval-binding.md)).
- Derived evidence bundle ([ADR-0018](docs/adr/0018-derived-evidence-bundle.md)).

## Owner decisions open
- License (no license granted yet).
- Independent review of the verifier (gates G0/G1).
- Customer validation (G3) and product vs control pack vs stop decision (G4).

## Archived
AC-11 competitor experiments (Promptfoo, Inspect, AGT), their workflows and the former status logs are preserved at tag `archive/stack-2026-12-13`.

## Next
Promote `spikes/mcp_lab/runner_v05.py` + `collector_v05.py` into `agentcheck run` (issue AC-10).
