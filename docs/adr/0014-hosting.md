# ADR-0014: Hosted reporting only

Status: Proposed | Date: 2026-12-08 | Owner: maintainer

## Context
Remote execution introduces tenant and isolation risks.

## Decision
Railway candidate, web/API and managed DB after demand; no hosted executor.

## Alternatives considered
Cloud agent sandbox immediately.

## Consequences
Lower cost; delayed remote execution.

## Validation and revisit trigger
Tenant, backup restore and privacy tests. Revisit if acceptance fails or scope changes; record superseding ADR.
