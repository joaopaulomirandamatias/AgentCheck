# ADR-0018 — Derived local evidence bundles
Status: Proposed | 2026-12-09
Context: FR-08/11 need stable offline artifacts; existing report and retest intentionally omit raw inputs and do not establish provenance.
Decision candidate: fixed flat directory, two profiles, deterministic JSON/HTML, versioned manifest with byte lengths and hashes, explicit integrity-only inspection distinct from governance verification. No raw data or auto-upload. Runtime changes require independent review of the candidate contract.
Alternatives: raw replay archive (privacy and trust risk), ZIP extraction (path traversal risk), self-attestation from hashes (invalid), database/hosted service (out of scope).
Consequences: byte integrity is useful but not authenticity, replayability or production evidence; external trusted inputs required. Review no-overwrite/atomic publication, path handling, exit code precedence, cross-artifact consistency, canonicalization and privacy.
Validation: candidate manifest shape tests; future filesystem/semantic tests and independent review as specified in ../architecture/evidence-bundle-v01-proposal.md. Does not supersede ADR-0015 or approve release.
