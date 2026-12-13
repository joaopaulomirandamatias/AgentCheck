# ADR-0011: Privacy by default

Status: Proposed | Date: 2026-12-08 | Owner: maintainer

## Context
Traces can contain secrets or personal data.

## Decision
Synthetic inputs and redact before persistence; hosted opt-in only.

## Alternatives considered
Store raw prompts; automatic upload.

## Consequences
Less diagnostic detail; lower exposure.

## Validation and revisit trigger
Canary and deletion tests. Revisit if acceptance fails or scope changes; record superseding ADR.
