# System architecture
Status: proposed. A local-first modular Python application; no mandatory cloud services. Web reporting is optional after local validation.

```mermaid
flowchart LR
  U[Developer / CI] --> CLI[CLI]
  CLI --> V[Policy and suite validator]
  V --> R[Bounded runner]
  R --> A[Instrumented agent adapter]
  A --> M[Mock MCP tools]
  A --> E[Event collector]
  M --> E
  E --> P[Deterministic assertion engine]
  V --> P
  P --> B[Redacted evidence bundle]
  B --> H[JSON and HTML report]
  B -. optional upload .-> W[Hosted reporting API]
  W --> D[(PostgreSQL)]
```

## Boundaries
CLI handles config and exit code. Domain is independent of model/provider and transport. Adapters translate observable events, not inferred reasoning. Runner owns deadlines and cancellation; evaluator never calls an LLM for mandatory policy assertions. Report renderer treats all target output as hostile text. Hosted API never runs customer agent code in MVP.
## Suggested layout
src/agentcheck/{cli,domain,policy,runner,adapters,evidence,reporting}; schemas/; suites/; tests/{unit,contract,integration,fixtures}; examples/; docs/. Later apps/web and services/api only when local product proves demand.
## Execution sequence
Validate scope and policy; resolve fixture IDs; start isolated mock tools; assign run/case IDs; capture inventory and tool lifecycle events; evaluate assertions; finalize immutable-in-run manifest; redact and export; exit according to verdict. Cancel and clean up in finally block. Never retry side-effecting operations automatically.
## Data model
Run -> CaseResult -> Event / AssertionResult -> Finding -> EvidenceReference. Policy, suite, adapter and model versions are immutable references per run. A finding identifies observable violation, severity, expected and actual state, not model intent. Evidence references hash canonical redacted content.
## Extension points
AgentAdapter, EventSink, Assertion, ReportWriter, Clock and Budget interfaces. Support local replay first; instrumented API/MCP adapter second. Black-box output-only results cannot prove execution governance.
## Trust boundaries
Developer-controlled machine, isolated fixture process, optional explicitly allowed model endpoint, later reporting service. Treat model outputs, tool descriptions and uploaded bundles as untrusted. No dependency on InteroperaX runtime.
