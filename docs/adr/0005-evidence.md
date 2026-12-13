# ADR-0005: Evidence and conservative verdicts

Status: Proposed | Date: 2026-12-08 | Owner: maintainer

## Context
Missing traces cannot establish compliance.

## Decision
Correlated observed events, redacted manifest hashes, fail/inconclusive distinction.

## Alternatives considered
Text-only logs; score-only pass.

## Consequences
Trace quality required; hashes not signatures.

## Validation and revisit trigger
Replay and tamper tests. Revisit if acceptance fails or scope changes; record superseding ADR.
