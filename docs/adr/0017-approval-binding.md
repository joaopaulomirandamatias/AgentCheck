# ADR-0017 — Explicit synthetic approval/argument binding
Status: Proposed (2026-12-09); independent semantics review required.
Context: v0.5 cannot establish FR-05 approvals or argument binding.
Candidate decision: separate v0.6 fixture/record contracts, exact synthetic argument digest, separate approval stream bound to run, unique one-use ID, inclusive logical expiry, known violation precedence. Preserve v0.5 API/wire format; no default migration until approved.
Alternatives: silent v0.5 expansion (reject); infer approval from allow (reject); general policy language or human authorization service (defer).
Consequences: new schemas/catalog and review, no wall-clock/identity authenticity, cross-run replay prevention or enforcement.
Validation: [proposal and acceptance matrix](../architecture/approval-v06-proposal.md), independent review, exact CI and compatibility. Not merge/release approval.
