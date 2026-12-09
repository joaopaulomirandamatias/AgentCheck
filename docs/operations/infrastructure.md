# Infrastructure and operations
## Local MVP
Reference laptop: 2 CPU cores available, 4 GB RAM available, Python 3.12 candidate, Git, isolated virtual environment; optional Docker for trusted fixtures. No GPU, Redis, Kubernetes, paid database or production network necessary. Verify supported OS via CI matrix (Linux first; macOS/Windows later).
## Hosted pilot (P1)
Railway or comparable PaaS: one web/API service and managed PostgreSQL; TLS, separate staging and production, private DB network, secret manager/environment injection. Start 0.5–1 vCPU and 512 MB–1 GB per app, DB 1 GB memory target; measure before sizing. No public runner or Docker socket. Upload redacted results only. Object storage only if artifact volume justifies it.
## Configuration
AGENTCHECK_OUTPUT_DIR, AGENTCHECK_MAX_CALLS, AGENTCHECK_TIMEOUT_SECONDS, optional provider API key locally. Hosted DATABASE_URL and auth credentials server-side only. No secrets in Git, reports or browser.
## Cost model
Local deterministic tests have no marginal model cost. Pilot budget hypothesis R$60–300/month including low-volume API usage; not a vendor quote. Hard spend caps and alerts; model cost = input/output tokens times provider rates; user-supplied keys preferred locally. Stop pilot if monthly budget exceeded.
## Delivery
PR lint/typecheck/unit/contract/integration, secret and dependency scans, markdown link validation, reproducible package build. No secrets on untrusted PR. Tag signed release after acceptance, retain artifacts and SHA. Use GitHub Actions for public project unless owner elects Woodpecker; neither configured yet.
## Operations
Health/readiness endpoints only for hosted service; redacted structured logs, error and latency metrics, budget alerts. Daily DB backups target; test restore before paid pilot, RPO 24h/RTO 8h provisional. Rollback app image to previous digest; forward-compatible migrations or restore plan. Incident and deletion drills before production. No deployment performed.
