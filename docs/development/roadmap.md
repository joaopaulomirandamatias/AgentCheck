# Spec-driven roadmap

> Historical product roadmap (design candidates). The approved experimental sequence in [next-cycle.md](next-cycle.md) and [current-baseline.md](current-baseline.md) takes precedence. AC-01–08 are not commitments to build; defer broad implementation pending G0–G4.
Single developer; estimates are planning assumptions (part-time 15–25 h/week). Local release first, no concurrent SaaS build.
| Epic | Work / dependency | Acceptance gate |
|---|---|---|
| AC-01 | bootstrap packaging, CLI, schemas | clean install, validate fixtures, CI smoke |
| AC-02 | policy evaluator and trace model; AC-01 | FR-04/05 deterministic paired tests |
| AC-03 | mock MCP and instrumented reference agent; AC-02 | FR-02/03/06/07 integration, no side effects |
| AC-04 | evidence and report; AC-02/03 | FR-08/09/10/11, tamper and HTML tests |
| AC-05 | research benchmark and docs; AC-04 | 20 cases, recorded metrics, reproducible demo |
| AC-06 | developer discovery and public launch; AC-05 | license approved, 5 interviews, 3 trials target |
| AC-07 | optional hosted pilot; AC-06 | actual repeat demand, tenant/privacy/restore gates |
| AC-08 | industrial profiles; AC-05 | separate scoped mock suite |
## Planning windows
Weeks 1–2 AC-01/02; 3–4 AC-03/04; 5–6 AC-05/06 if gates satisfied; hosted pilot only afterward. Re-estimate after first vertical slice. No deadlines guaranteed.
## Ticket template
Problem, requirement IDs, scope/non-goals, interfaces, threat changes, acceptance tests, evidence at commit SHA, dependencies, rollback. One independently reviewable vertical slice per PR.
## Definition of done
Spec reviewed, unit/contract/integration tests pass, no secret or critical security findings, docs/ADR updated, observable acceptance evidence, reproducible commands and release limitations. Never mark implementation complete on documentation alone.
