# ADR-0012: Separate deterministic and stochastic validation

Status: Proposed | Date: 2026-12-08 | Owner: maintainer

## Context
Model outputs vary and seeded tests can bias claims.

## Decision
Paired fixtures, labeled corpus, replay and independent metrics.

## Alternatives considered
Single demo as proof; unqualified score.

## Consequences
Scientific rigor with time cost.

## Validation and revisit trigger
Reproducible benchmark report. Revisit if acceptance fails or scope changes; record superseding ADR.
