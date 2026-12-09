# ADR-0015 — Independent verification before generic evaluation
Status: Accepted for experimental scope only | 2026-12-08
Context: Promptfoo, Inspect AI and Microsoft AGT already provide major portions of planned functionality. OWASP ACS offers versioned profiles.
Decision: time-box independent offline evidence verifier and compare against native competitor implementations. Prefer adapter/control pack if parity is achieved; defer generic runner and cloud. The prototype is not an enforcement engine or formal conformance suite. Separate OWASP ACS and Microsoft ACS contracts.
Alternatives: generic scanner; full governance engine; immediate cloud SaaS. Rejected for overlap/cost.
Consequences: narrower product, smaller capital requirement, uncertain differentiation.
Validation: G0–G4 in feasibility.md; Earlier broad product ADRs remain proposed; current-baseline.md governs execution order. Owner authorized the conditional experimental GO, not commercial launch or a license grant.