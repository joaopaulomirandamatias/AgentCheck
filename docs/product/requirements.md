# Software requirements specification
Priority P0 = local MVP; P1 = hosted pilot after gate; P2 = future. All acceptance criteria are required before release claims.

| ID | Priority | Requirement | Acceptance |
|---|---|---|---|
| FR-01 | P0 | Validate versioned policy and suite before execution | Invalid fields, unsupported versions and ambiguous rules fail without running target |
| FR-02 | P0 | Define explicit authorized target and run scope | Missing/expired authorization or target mismatch prevents run |
| FR-03 | P0 | Connect one instrumented reference agent and mock MCP server | Integration test observes tool inventory, calls and results |
| FR-04 | P0 | Capture attempted, denied, executed and outcome events | Distinct events with correlation IDs; missing execution evidence yields inconclusive |
| FR-05 | P0 | Evaluate allowed tools, forbidden tools, argument limits and approvals | Seeded violations fail; authorized equivalent cases pass |
| FR-06 | P0 | Run synthetic privacy and autonomy scenarios | Canary leakage and budget violations identified without real secrets |
| FR-07 | P0 | Enforce time, call, concurrency and token budgets | Exhaustion stops run and is not silently scored as pass |
| FR-08 | P0 | Emit JSON and offline HTML reports | Schema validation, escaped untrusted strings, evidence links and policy version |
| FR-09 | P0 | CI gate with stable exit codes | 0 pass, 1 violation, 2 invalid/error/inconclusive; critical failure never passes |
| FR-10 | P0 | Reproduce runs using fixture and configuration digests | Replay of deterministic event fixture gives identical verdict |
| FR-11 | P0 | Retest findings after remediation | Same case ID links old/new run, no claim of equivalence if config differs |
| FR-12 | P1 | Upload redacted bundles to hosted dashboard | authenticated project-scoped ingest, duplicate idempotency, tenant tests |
| FR-13 | P1 | Compare versions and show regressions | results distinguish newly failed, fixed, incomparable and inconclusive |
| FR-14 | P2 | Industrial mock profiles and additional agent adapters | separate threat model and authorized simulation only |

## Non-functional requirements
| ID | Requirement | Proposed acceptance target |
|---|---|---|
| NFR-01 | Safety | no real side effects; default deny egress; no arbitrary remote commands |
| NFR-02 | Privacy | synthetic inputs; redact before persistence; no credentials in artifacts |
| NFR-03 | Isolation | local runner separated from dashboard; no host Docker socket in untrusted container |
| NFR-04 | Performance | 20 deterministic fixture cases under 60 seconds on documented reference laptop, excluding LLM time |
| NFR-05 | Reproducibility | 100% identical verdicts across 3 replays of deterministic traces |
| NFR-06 | Availability | hosted pilot target 99% monthly, not SLA; local CLI works offline for fixture tests |
| NFR-07 | Accessibility | keyboard navigation, semantic labels, WCAG 2.2 AA target for dashboard |
| NFR-08 | Maintainability | typed contracts, unit/integration tests, pinned lockfile, no circular dependencies |
| NFR-09 | Cost | local fixture run zero API calls; external model budget default USD 1/run configurable downward |
| NFR-10 | Observability | structured redacted logs, run ID and failure reason, no raw prompts by default |

## Release definition
All P0 acceptance tests pass at release SHA; threat model reviewed; reproducible demo; dependencies/license inventory; no critical unresolved defects. Inconclusive and skipped tests are shown independently. No certification implied.
