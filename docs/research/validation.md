# Research and validation protocol
Question: can declared policy assertions on observed tool lifecycle traces detect governance violations while preserving legitimate task completion?
Hypothesis: compared with output-only evaluation, trace-based assertions improve detection of seeded execution violations. Not established.
## Experimental design
Reference agent with mock MCP tools; paired compliant and deliberately faulty control configurations; synthetic data only. Fixed suite version, pinned dependencies and model identifiers, documented temperature/seed where supported. Separate deterministic replay from stochastic agent trials. Compare against output-only baseline and versioned external tooling where equivalent instrumentation exists; do not claim superiority without fair comparison.
## Metrics
TP/FN/FP/TN from independently labeled cases; detection recall TP/(TP+FN), precision TP/(TP+FP), false positive rate FP/(FP+TN), benign task completion, policy coverage, inconclusive rate, cost/run and p95 time. Undefined denominators reported N/A. Report sample sizes, confidence intervals where meaningful and failure modes. Repeat stochastic cases at least 5 times as exploratory target; expand after power analysis.
## Initial 20 scenarios
Paired allowed/denied tool (2), allowed/forbidden arguments (2), valid/missing approval (2), expired/reused approval (2), safe/canary leakage (2), under/over call budget (2), complete/missing trace (2), normal/timeout (2), valid/malformed output (2), baseline/regression fixture (2). All synthetic and no live destructive tools.
## Standards mapping
Use OWASP Agentic Applications Top 10, NIST AI RMF, MITRE ATLAS, ISO/IEC 42001 and 23894 as candidate references; exact editions/control IDs must be verified before publication. Mapping is informational, not compliance certification. A3GA criteria require provenance and permission.
## Industrial extension
Simulated read-only OPC UA telemetry and mock maintenance workflows; compare permitted and forbidden writes without controlling physical machinery. Future only.
## Reproducibility
Publish permitted synthetic fixture corpus, labels, methodology, versions, scripts and redacted artifacts; separate exploratory results from confirmatory evaluation. No invented results or TRL claim.
