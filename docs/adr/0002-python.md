# ADR-0002: Python modular monolith

Status: Proposed | Date: 2026-12-08 | Owner: maintainer

## Context
Existing evaluation ecosystem and solo development.

## Decision
Python 3.12 candidate, typed domain, pytest; no mandatory service.

## Alternatives considered
TypeScript-only; mixed stack immediately.

## Consequences
Faster experimentation; web stack separate later.

## Validation and revisit trigger
Package and CI smoke on Linux. Revisit if acceptance fails or scope changes; record superseding ADR.
