# ADR-0004: Declarative policy and deterministic assertions

Status: Proposed | Date: 2026-12-08 | Owner: maintainer

## Context
LLM judgments are not sufficient for mandatory rules.

## Decision
Versioned policy schema, deny precedence, deterministic checks.

## Alternatives considered
Free-text policies; LLM-as-judge for gate.

## Consequences
Predictable results; limited expressivity.

## Validation and revisit trigger
Boundary and malformed-input tests. Revisit if acceptance fails or scope changes; record superseding ADR.
