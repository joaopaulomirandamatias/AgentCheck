# AC-11 — Independent synthetic effect inventory versus signed receipts

Predeclared component experiment; results pending until exact-source CI. Pinned Microsoft AGT revision 2a3d2529f5ab5584dca18af397f9ef13b1dee27e, same native receipt library as PR #39/#40. The trusted synthetic plan specifies two allowed decisions and one denied decision; observed effect rows are a separate explicit synthetic input, never derived from receipts. Receipt IDs correspond to operation IDs by construction in this lab only; no claim that this is a native cross-system correlation contract. The native argument hash helper is used to prepare the plan, not independent cryptographic recomputation. No actual tool execution or external collector. Custom exact multiset checks compare decision inventory and separate effect inventory; they are not native AGT controls or a new AgentCheck runtime contract.

| Scenario | Native chain | Receipt inventory | Effect inventory |
|---|---|---|---|
| I01 intact | valid | match | match |
| I02 empty receipts | valid | mismatch | match |
| I03 truncated prefix | valid | mismatch | match |
| I04 signed other session | valid | mismatch | match |
| I05 signed allow instead of expected deny | valid | mismatch | match |
| I06 missing allowed effect | valid | match | mismatch |
| I07 effect for denied operation | valid | match | mismatch |
| I08 unexpected effect | valid | match | mismatch |
| I09 duplicate effect | valid | match | mismatch |
| I10 unsigned last receipt | invalid | not evaluated | match |

Acceptance: native signature/chain result from exact upstream library, all ten frozen triples recorded and six offline test methods, exact-revision CI green. Invalid native response or malformed inventory raises an execution error. No combined full governance verdict, no proof of actual effect/provenance or native completeness, no changed original 24-case corpus. Keys ephemeral, synthetic IDs only, no raw keys output; no new mandatory dependency. Internal review only. Independent corpus, FR-05 and derived bundle review remain open.


Observed at source 8fb3e94c8a302a1f687b3e0939d48992188afad7: [native job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48607963501/job/149372077473) six harness methods OK, 10/10 predeclared triples matched; nine chains valid, eight of those had a receipt or effect inventory mismatch; the unsigned case had invalid chain and receipt inventory NOT_EVALUATED. [Artifact](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48607963501/artifacts/16434411443), service digest sha256:cc0ee8fb3671170d88b8a782b3c5ae94a9f7f90e09deff45bd6dfc212e794c49 (not independently rehashed). Exact log JSON in ac11-independent-effect-inventory-observation-20261210.json. The two inventories are custom experimental checks on separately supplied synthetic values, not native AGT functionality, real instrumented effects, or a governance verdict. The original frozen benchmark is unchanged. Next evaluate a separately instrumented synthetic observer with explicit correlation.
