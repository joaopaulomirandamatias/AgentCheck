# Competitive benchmark — 2026-12-08
Status: documentary review, not executed benchmark. Sources are official documentation/repository pages, reviewed on this date. Capabilities are documented claims, not validated performance. Absence of evidence is not evidence of absence.

| Project | Documented capability | Overlap / action |
|---|---|---|
| [Promptfoo](https://www.promptfoo.dev/docs/tracing/) | OTLP traces, tool sequence/input checks, grading; [coding-agent evals](https://www.promptfoo.dev/docs/red-team/coding-agents/) include protected verifiers and canaries; CLI/CI | Very high direct overlap; use as comparator, do not recreate generic runner |
| [Inspect AI](https://inspect.aisi.org.uk/) | datasets, agents, scorers, MCP, external agents, view, [sandboxes](https://inspect.aisi.org.uk/sandboxing.html) | High overlap; preferred candidate for optional execution adapter; [MIT](https://github.com/UKGovernmentBEIS/inspect_ai/blob/main/LICENSE) |
| [Microsoft AGT](https://github.com/microsoft/agent-governance-toolkit) | policy engine, audit, runtime, MCP security, compliance, chaos testing, conformance tests | Very high governance overlap; target for independent validation, not replacement; [MIT project announcement](https://commandline.microsoft.com/agent-control-specification-runtime-governance/) |
| [OWASP Agent Control Standard](https://owaspacs.org/docs/spec/conformance/) | versioned profiles, hooks, dispositions, traces, inventory, replay/signatures | Standard and reference implementations, not simply competitor; profile subset validation candidate |
| [AgentDojo](https://github.com/ethz-spylab/agentdojo-core) | simulated tools, task utility and injection success | Research baseline; defer integration until trace contracts work |
| [DeepEval](https://deepeval.com/docs/metrics-tool-correctness) | deterministic tool matching, arguments/results/order, optional LLM judgement | High overlap for tool correctness; comparator |
| [Snyk Agent Scan](https://github.com/snyk/agent-scan) | MCP/agent/skill security scanning | Complementary inventory audit; no duplicate scanner |
| [PyRIT](https://github.com/microsoft/PyRIT) | red-team framework, multi-turn tests, UI | Optional later comparator; old Azure repository archived |
| [Garak](https://github.com/NVIDIA/garak) | probes/detectors and model/application vulnerability scanning; Apache-2.0 | Not core; no duplicate probe library |
| [ARTEX](https://github.com/BaaRai/ARTEX) | autonomous penetration testing with evidence | Not a core dependency; AGPL-3.0 |

## Crucial distinctions
OWASP Agent Control Standard (release 0.1.6, instrument specification version 0.1.0) and Microsoft's Agent Control Specification are not interchangeable just because both abbreviate ACS. Microsoft [compatibility spec](https://github.com/microsoft/agent-governance-toolkit/blob/main/policy-engine/spec/SPECIFICATION.md) documents upstream engine 0.4.0-alpha.4 and distinct manifest versions. Pin contracts separately and validate adapters; do not assume interoperability. OWASP [trace spec](https://owaspacs.org/docs/spec/trace/) explicitly distinguishes self-reported telemetry from independently attested evidence. Its current docs report no ACS-Trace conformance claims for reference components. OWASP also has an interoperability initiative with AGT: this is a moving market and gap may close.
## Candidate wedge
A small offline governance regression verifier that compares declared expectations against independent mock-tool effects and correlated traces, distinguishes denied attempts from actual side effects, detects missing evidence and reports coverage by versioned control. Not a new runtime policy language, general eval framework, scanner or certification authority.
## Falsification
Implement identical paired fixtures in AgentCheck and Promptfoo/Inspect/AGT using their native mechanisms. If native config delivers the same verdict/evidence with comparable setup, prefer publishing an adapter/control pack rather than standalone engine. Evaluate setup minutes, custom LOC, false positives, false negatives, inconclusive handling, trace provenance, CI integration and cost. No unique feature or market gap confirmed yet.
## Commercial diligence
Open-source incumbents constrain pricing. Interview five teams; require three independent trials and one repeat CI adoption before hosted product. Seek evidence of willingness to pay for cross-framework control packs and audit artifacts. Enterprise competitors and current pricing still require further research.

## Observed AC-11 experiments — 2026-12-10

The documentary review above is historical; subsequent experiments provide bounded native-component evidence, not full parity. The frozen 24-case corpus and the original historical custom-rule comparator are unchanged.

| Native experiment | Denominator and observed results | Evidence scope |
|---|---|---|
| Promptfoo 0.127.0 allowlist | 20 accept, 4 reject / 24 | Observed tool-name allowlist, separate projected inputs |
| Promptfoo 0.127.0 inventory | 16 accept, 8 reject / 24 | Decision inventory cardinality and containment |
| Inspect AI 0.3.295 sequence format | 20 accept, 4 reject / 24 | Projected sequence-format check |
| Promptfoo 0.127.0 trajectory | 15 accept, 6 reject, 3 not applicable / 24 (21 executed) | Per-operation native subsequence assertion |
| Microsoft AGT stock Rego helper, OPA 1.23.1 | 5 deny, 7 no verdict / 12 | Pre-tool hash comparison; separate synthetic inputs |
| Microsoft AGT stock SDK 0.4.0b0 + OPA 1.23.1 | 4 allow, 5 deny / 9 scored; 2 allow, 2 deny / 4 unscored | Actual SDK pre-tool stock policy composition; separate synthetic inputs |

The four native components on the original 24-case corpus accepted eight cases in descriptive intersection, including T08, T09, T14 and V07, whose frozen full verdict is not PASS. See [support matrix](https://github.com/joaopaulomirandamatias/AgentCheck/blob/archive/stack-2026-12-13/docs/research/ac11-support-matrix.md). This is not a combined execution. Neither AGT probe is joined to the 24 cases: no common per-case outcome was measured. No cross-scope accuracy, sensitivity, false-positive rate or competitive ranking follows from these counts.

### AGT helper versus host dispatcher

Pinned AGT revision: 2a3d2529f5ab5584dca18af397f9ef13b1dee27e. The [helper result](https://github.com/joaopaulomirandamatias/AgentCheck/blob/archive/stack-2026-12-13/docs/research/ac11-agt-content-hash-observation-20261210.json) and [SDK result](https://github.com/joaopaulomirandamatias/AgentCheck/blob/archive/stack-2026-12-13/docs/research/ac11-agt-dispatcher-observation-20261210.json) are separate exact CI transcriptions. Correspondences below are semantic, not a new paired trial.

| Input condition | Helper | Stock SDK |
|---|---|---|
| Matching declared and observed hash strings | H01 NO_VERDICT | D01 allow |
| Different strings / missing observation | H02/H03 DENY | D02/D03 deny |
| Missing declared hash / both absent | H05/H06 NO_VERDICT | D04/D05 allow |
| Identical malformed strings (different literal values across probes) | H09 NO_VERDICT | D10 allow, exploratory |
| Integer observation / null observation | H04/H11 DENY | D11/D13 deny, exploratory |
| Integer declaration | H07 NO_VERDICT | D12 allow, exploratory |
| Disabled hash enforcement | Not probed | D06 allow |
| Budget limit with matching or mismatching strings | Not probed | D07/D08 deny, budget reason |
| Mismatch below budget | Not probed as budget composition | D09 deny, hash reason |

NO_VERDICT is not ALLOW; D01/D04/D05/D10/D12 show the configured stock policy's actual composed decision instead. The stock dispatcher gives the budget reason precedence in D08; the result is not a general priority proof. All nine scored predictions matched, four exploratory observations stayed outside the denominator, and no actual target tool was executed. Neither trial demonstrates absence of other AGT validation, hash recomputation by other layers, authentic trace provenance or complete governance verification. AgentCheck's proposed wedge remains post-effect verification against declared expectations and separately observed effects; a native AGT evidence-export or equivalent post-effect comparison is still needed before deciding parity.

### Effort and reproducibility

The direct helper required 119 physical source lines in its experimental harness; the SDK trial required 185, counted from their exact repository source files (including blanks/comments; not comparable to semantic custom grader LOC). Both used zero custom policy grader LOC. The helper's recorded 1 second preparation covers the OPA binary verification stage only, excluding checkout. SDK setup was approximately 146.7 seconds in the final job from the start of Record pinned inputs (13:43:29.070Z) to the start of Run harness tests and actual SDK dispatcher (13:45:55.791Z), including pinned SDK source compilation, installation and OPA verification, excluding checkout. These are different setup boundaries; no performance comparison or repeated-run latency estimate is established. No model calls or paid runtime required by either probe. Dependency/license due diligence, independent corpus, external review and customer demand remain open. Artifact hashes are service/log reported, not independently rehashed.

G2 remains open; G3/G4 and product-versus-plugin decision remain open. Do not treat component concordance as complete native parity or release approval.


### Native AGT offline receipt chain (separate synthetic component)
The pinned stock verify_receipt_chain accepts a valid signed chain and rejects internal omission, reordering, duplicate receipt IDs, tampered signed fields, unsigned receipts, untrusted signers and missing required external authorization in the tested configuration. Empty chains, valid prefixes, signed denials and a contiguous cross-session receipt were accepted (12/12 predictions matched, five valid/seven invalid). Unlike the preventive dispatcher, this is a genuine offline receipt verification capability, but its tested input does not contain an independently expected closed effect inventory or terminal commitment. Thus it is not equivalent to the frozen 24-case post-effect benchmark; no full verdict or competitive superiority claim. See [protocol and actual evidence](https://github.com/joaopaulomirandamatias/AgentCheck/blob/archive/stack-2026-12-13/docs/research/ac11-agt-receipt-chain.md) and [observed rows](https://github.com/joaopaulomirandamatias/AgentCheck/blob/archive/stack-2026-12-13/docs/research/ac11-agt-receipt-chain-observation-20261210.json).


### Native AGT receipt CLI versus configured library (separate paired component)
Ten predeclared pairs matched in exact native CI (see [protocol](https://github.com/joaopaulomirandamatias/AgentCheck/blob/archive/stack-2026-12-13/docs/research/ac11-agt-receipt-cli.md) and [observed rows](https://github.com/joaopaulomirandamatias/AgentCheck/blob/archive/stack-2026-12-13/docs/research/ac11-agt-receipt-cli-observation-20261210.json)). The stock CLI accepted six exports and rejected four; the library with explicit trusted signer configuration accepted five and rejected five. Three pairs diverged: duplicate IDs and a different signer passed the CLI but failed the configured library; incorrect export-only payload_hash failed the CLI but passed the typed library. The CLI has no trusted signer list argument, distinct from its trusted authorizer argument. These results characterize the two tested entry points/configurations, not the overall toolkit or a vulnerability claim. Both accepted an empty chain, valid prefix and absent exported hash. No actual effects, expected closed inventory, full governance verdict or original 24-case benchmark comparison; no competitive superiority claim. Setup 5 seconds (dependency installation/version check, excluding checkout), zero custom policy grader LOC. Independent review and G2 remain open.


Observed at source 8fb3e94c8a302a1f687b3e0939d48992188afad7: [native job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48607963501/job/149372077473) six harness methods OK, 10/10 predeclared triples matched; nine chains valid, eight of those had a receipt or effect inventory mismatch; the unsigned case had invalid chain and receipt inventory NOT_EVALUATED. [Artifact](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48607963501/artifacts/16434411443), service digest sha256:cc0ee8fb3671170d88b8a782b3c5ae94a9f7f90e09deff45bd6dfc212e794c49 (not independently rehashed). Exact log JSON in ac11-independent-effect-inventory-observation-20261210.json. The two inventories are custom experimental checks on separately supplied synthetic values, not native AGT functionality, real instrumented effects, or a governance verdict. The original frozen benchmark is unchanged. Next evaluate a separately instrumented synthetic observer with explicit correlation.
