# AC-11 descriptive cross-component support matrix

Run from repository root:

```sh
python experiments/ac11-support-matrix/matrix.py
python -m unittest discover -s tests -p 'test_support_matrix.py' -v
```

The matrix consumes the three committed observation transcriptions and the two frozen corpora (24 cases). It does not rerun comparators, infer an AgentCheck verdict, perform a combined native execution, or verify raw artifacts. The three separate component experiments are Promptfoo effect tool allowlist, Promptfoo decision inventory, and Inspect sequence format. Each source revision and CI run/job ID is carried forward. Agreement is only against each component's own expected result, not governance accuracy. Eight frozen non-PASS cases accepted by all three were previously observed; this generator computes rather than hardcodes that intersection. Missing/duplicate cases, wrong label or unknown scores fail; disagreement is preserved. AGT's two custom-rule decisions are a different scope and not joined as if they were 24 case-level outcomes. Historical custom-rule results are separate. Independent review and full parity are not established. No extra dependencies, network or API calls. G2 remains open.

## Checkpoint 29 — transcription integrity
The first generator accepted a jointly rewritten component expected/observed pair and did not pin loaded corpus bytes. Require original Git blob IDs (same IDs as the native trial), compare component expectations with the predeclared rejection sets in the three trial specifications, preserve actual disagreements and reject changed expectations. Three regression methods cover both directions of expectation drift and valid-JSON corpus byte mutation. No change to frozen inputs, historical classifiers or source observations. This is consistency verification, not a signature, raw artifact validation or independent audit. Exact CI pending.

## Checkpoint 36 — four-component matrix
Add the exact trajectory observation from PR #30 as a fourth separately executed component. Its frozen expectation is 15 ACCEPT, six REJECT and three NOT_APPLICABLE. Preserve NOT_APPLICABLE explicitly: it is neither acceptance nor a native assertion. Agreement includes matching non-executions, and separate executed case/match counts show the actual denominator (21 cases, 26 per-operation assertions). The four-way descriptive intersection contains eight cases, four frozen non-PASS (T08, T09, T14, V07). Prior three-way observations remain unchanged. No combined native execution, new comparator run, full governance verdict, source authentication or independent audit. Reject expectation drift and inconsistent native execution counts; preserve actual disagreements. Exact CI pending.

## Checkpoint 37 — historical source binding
The previous matrix accepted any syntactically valid SHA and positive workflow/job IDs, including an unrelated trial's genuine tuple. Pin each transcription to its exact source commit, workflow run and job, checked against GitHub Actions metadata. Reject substitution of any one field or another trial's full tuple. Keep observed outcomes (including disagreements) and frozen expectations unchanged. This is offline reference consistency, not authentication of the transcription, signature verification, or independent artifact validation. A future trial or replacement source requires an explicit reviewed inventory update. No extra dependencies or new native execution.
