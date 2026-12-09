# ADR-0016 — Bind observed replay to expected fixture
Status: Proposed for AC-09 experimental implementation | 2026-12-09.
Context: v0.4 permits incomplete sequence domains and does not independently declare expected decisions per operation.
Decision: versioned v0.5 fixture and record, explicit expected decision and closed inventory, run/fixture binding, bounded contiguous shared sequence and terminal digests. Keep v0.4 API for reproducibility, explicit legacy CLI opt-in. Stable diagnostic control IDs; no raw target output. Do not interpret digests as signatures or synthetic events as independent attestation.
Alternatives: patch historical v0.4 silently; adopt a heavyweight runtime schema dependency. Rejected for reproducibility and local-first scope.
Consequences: deliberate breaking CLI default in experimental alpha; old benchmark reproducibility preserved. Additional fixture authoring burden.
Validation: paired cases, shape schemas and runtime cross-field checks, exact revision CI, external review before gate closure.
