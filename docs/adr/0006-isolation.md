# ADR-0006: Safe fixture execution

Status: Proposed | Date: 2026-12-08 | Owner: maintainer

## Context
Agent actions may have real effects.

## Decision
Mock tools, explicit scope, restricted runner; no arbitrary hosted code.

## Alternatives considered
General pentest runner; unrestricted network.

## Consequences
Safer MVP; no real production verification.

## Validation and revisit trigger
Negative scope/network tests. Revisit if acceptance fails or scope changes; record superseding ADR.
