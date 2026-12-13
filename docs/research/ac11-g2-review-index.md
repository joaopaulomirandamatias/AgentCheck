# AC-11 / G2 independent review preparation (2026-12-10)

Status: internal consolidation, NOT independent approval. The product-versus-control-pack decision remains open.

## Reproduce the historical index

```sh
python experiments/ac11-g2-review-index/index.py
python -m unittest discover -s tests -p 'test_ac11_g2_review_index.py' -v
```

Nine later component trials are indexed with fixed exact transcription Git blob IDs, source revision, workflow, job and artifact identifiers. The index recomputes per-trial match counts and excludes the four unscored dispatcher rows from the scored denominator. It emits no pooled accuracy or governance PASS. It fails on missing or modified bytes, including semantically identical JSON rewrites. This is a trusted-checkout consistency check, not a signature, independent artifact verification, or a new native trial. The two older flat transcriptions get their source references from the evidence registry. The four projected Promptfoo/Inspect experiments on the frozen 24-case corpus are separately summarized by [the support matrix](ac11-support-matrix.md); do not combine their denominators with these trials.

## What the evidence supports

| Evidence layer | Bounded finding | Remaining gap |
|---|---|---|
| Stock Rego helper and SDK | Pre-tool hash and budget decisions in pinned configurations | No post-effect observation; helper NO_VERDICT is not ALLOW |
| Receipt chain and CLI | Cryptographic/structural validity; entry-point differences | Valid prefix/empty chain can be accepted; trust configuration matters |
| Synthetic inventory | Separate expected decisions and supplied effects can reveal disagreement with valid receipts | Supplied values are not instrumented observations |
| Mock SQLite observer | Committed synthetic inserts can be observed | Shared trust domain, limited effect type |
| Receipt/resource and MCP correlation | Separate evidence dimensions; actual local stdio mock effects | Signed claims are predeclared; no transparent interception or independent attestation |
| Native explicit callback | Signed native decision not equivalent to callback success or committed effect; error field not covered by tested signature | Inline fallback; no general Cedar or transport claim |

No common full native verdict was executed over the complete 24-case frozen corpus. No comparable cross-tool latency, complete integration effort, independently sourced validation corpus or statistically supported competitive superiority claim. No claim of vulnerabilities in general AGT deployments.

## Review checklist (not yet satisfied)

1. Independently retrieve exact source and CI artifacts, recompute their hashes and compare the transcriptions; inspect provenance, not just byte consistency.
2. Reproduce the frozen corpus and separate trial protocols without changing labels; report disagreements, non-applicable, runtime errors and gaps.
3. Review the verifier, observer trust domains and threat model; assess fixture and configuration equivalence, leakage, missing evidence, and failure precedence.
4. Establish comparable native full-verdict coverage or document why unavailable; measure comparable setup/maintenance effort and dependencies before recommending standalone versus adapter/control pack.
5. Record independent reviewer identity, scope, exact revision, findings and disposition. Do not close G2 on internal review or green CI. FR-05 and derived bundle runtime remain blocked on independent specification review; G3/G4 require human/customer and licensing decisions.

No new target execution, dependency, service, schema, frozen-case or product runtime changes.
