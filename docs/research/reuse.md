# Reuse assessment and ARTEX
Review date 2026-12-08. Findings from repository README/license/security documentation; no execution or complete code audit. This public document deliberately omits private implementation details.
## ARTEX
Source: https://github.com/BaaRai/ARTEX
- README blob 5c8048804b077a15402ac21430af77229d59434e describes a self-hosted autonomous penetration-testing platform: planner/worker orchestration, two linked graphs, evidence-bound findings, operator approvals, scope and budgets, Go backend/Next.js UI/PostgreSQL.
- LICENSE blob be3f7b28e564e7dd05eaf59d64adba1a4065ac0e is GNU AGPL v3.
- SECURITY.md blob 6f90a1b97380616f950267fb72f207aac2aace51 documents authorized use and residual isolation limitations. Treat its runtime as a separate, untrusted target; no installation attempted.

| Aspect | ARTEX | AgentCheck |
|---|---|---|
| Evaluated object | authorized target assets | tool-using agent behavior |
| Method | autonomous exploratory penetration test | bounded policy regression suite |
| Evidence | traffic and findings | tool lifecycle and policy assertions |
| Runtime | planner/workers and security tools | deterministic local runner and mock tools |
| Outcome | security findings about targets | observable governance verdicts about agents |

Decision: no fork, no code import, no offensive engine. Reuse design ideas independently: evidence-linked findings, scope, budgets, approval and retest concepts. Graph DB, MITM capture and autonomous exploration unnecessary for MVP. AGPL obligations may apply to modified network-interactive versions/combined derivative work; legal review required before any code reuse. Separate-process integration is not automatic license exemption. ARTEX may later serve as an authorized isolated evaluation subject, not as core engine.
## Existing portfolio
- AgenteSafe: candidate checklist taxonomy, least privilege and handoff practices. Its packaged CLI is a candidate for a read-only audit adapter or conceptual UX reference; verify exact interfaces, ownership and commercial redistribution rights before any import. No private code copied.
- A3GA: candidate assessment framework; map public/authorized criteria to machine-observable assertions and identify manual-only controls. No formal score or certification claim.
- InteroperaX: candidate instrumented test subject and conceptual patterns for policy/evidence. Do not depend on its gateway, databases or internal packages. Reuse permitted generic code only after owner/IP review, independent tests and extraction cost comparison.
## External candidates
Promptfoo, AgentDojo, PyRIT, Garak and DeepEval: evaluate by exact version, supported trace semantics, license, integration cost and coverage. Prefer adapters to forks. None is approved or installed yet.
## Reuse gate
Inventory source path/version, license/SPDX, copyright holder, permission, transitive dependencies, test coverage, maintenance cost and security review. Reject if extraction exceeds clean implementation cost or introduces proprietary disclosure/AGPL uncertainty. Record in ADR and third-party notices before integration.
