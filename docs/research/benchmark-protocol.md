# Native competitor comparison protocol — AC-11
Use frozen corpus [temporal-v1](../../spikes/replay/fixtures/temporal-v1.json), version 1.0, for an initial offline parity exercise. Record exact tool version, commit, license, environment, install command, configuration and elapsed setup time. Do not mutate labels to fit a tool.
## Procedure
1. Run AgentCheck and record case-level actual verdicts and diagnostics at exact commit.
2. Implement equivalent assertions using native Promptfoo tracing/assertion APIs, Inspect AI scorers, and Microsoft AGT conformance/evidence mechanisms. Do not call AgentCheck from the comparator. Pin versions and record any custom glue LOC.
3. For each case record PASS/FAIL/INCONCLUSIVE/UNSUPPORTED/ERROR, raw artifact reference, wall time, API usage and reason. Unsupported is not a successful detection. Compare both native-only and native-plus-custom-code if needed.
4. Distinguish verdict agreement, violation recall, false positive rate, inconclusive handling and coverage. Report counts/denominators; no claimed superiority on synthetic fixtures alone.
5. If native comparator reproduces results with comparable effort, prefer adapter or control pack. Document limitations and independent review.
## Results
Not executed. This is a protocol and dataset, not a completed comparison. No external dependency install or LLM calls in this cycle. G2 remains open.
