# AC-11 — Mock committed-effect observer

Follow-up to PR #41, which used separately supplied synthetic effect rows. This experiment creates a temporary SQLite mock resource, executes parameterized inserts and observes the committed resource inserts through a database trigger and a separately opened read-only connection. Rollback rolls back both resource and observation. The expected inventory is separate from the read path. This is an insert-only controlled simulation, not a native AGT experiment, external independent attestation, general change-data-capture system or production observer. Operation and session IDs are assigned by the trusted harness; they are not authenticated. The writer, database and observer share a trust domain, and availability is explicitly simulated, not inferred from an empty query.

## Predeclared acceptance
- Exact bounded multiset of operation, session and actual stored value; preserve duplicates; reject malformed rows and combined count above 128.
- Missing, extra, duplicate, wrong session/value and rolled-back expected insert mismatch.
- A rolled-back unexpected insert is not a committed effect.
- Unavailable observer is NOT_EVALUATED, distinct from a successfully observed empty inventory.
- Six focused tests and nine frozen component scenarios pass, exact revision CI green; no full governance or native AGT result.

| Case | Scenario | Expected |
|---|---|---|
| M01 | Both expected inserts commit | MATCH |
| M02 | Missing expected insert | MISMATCH |
| M03 | Unexpected denied-operation insert commits | MISMATCH |
| M04 | Duplicate insert commits | MISMATCH |
| M05 | Wrong session | MISMATCH |
| M06 | Wrong stored value | MISMATCH |
| M07 | Unexpected insert rolls back | MATCH |
| M08 | Observer unavailable | NOT_EVALUATED |
| M09 | Expected insert rolls back | MISMATCH |

Run locally with standard library only:
```sh
python -m unittest discover -s tests -p 'test_ac11_mock_effect_collector.py' -v
python experiments/ac11-mock-effect-collector/trial.py
```
No network, external targets, persisted secrets, arbitrary commands, native AGT or new runtime dependencies. Output is a component matrix with counts, not raw observed values. No change to the original frozen benchmark. Local focused tests 6/6 and probe 9/9 passed before submission. Exact code/test blobs and CI must be verified after publication.


## Checkpoint 47 — exact source CI observed (2026-12-10 BRT)
Draft [PR #42](https://github.com/joaopaulomirandamatias/AgentCheck/pull/42), source cbcebf38c0e7c16773b13d98b77fd0771fdb2757: [package](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48620801478/job/149418213560) 188 OK (3.971s; six new methods), [replay](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48620801619/job/149418213787) 17 OK (0.009s), [MCP](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48620802560/job/149418214649) 20 OK (11.494s), total 225 main-suite methods. [Mock collector job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48620802692/job/149418214335) six repeated focused methods OK (0.072s), 9/9 frozen component predictions matched: two MATCH, six MISMATCH, one NOT_EVALUATED. All four applicable source workflows successful. Local six focused methods passed (0.167s) and local nine-case probe matched; exact local code/test Git blob hashes b4af8d93248dbf09033d8838988ad8036c7ba948 and 1e28bedce891816e467d3a57583f156ff03c1c66 verified against committed files. Exact CI log matrix archived in docs/research/ac11-mock-effect-collector-observation-20261210.json. [Artifact](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48620802692/artifacts/16442530260) 407 bytes, service digest sha256:f7b7402965fa48db7ff1445b8fc638057574a2509a93b7192e3e379f1ce570c2, not independently downloaded/rehashed in this cycle. Other executor last run completed on inspection. Controlled insert-only mock; shared database/harness trust domain; no proof of independent provenance, actual AGT correlation or full governance. No runtime/contracts/frozen benchmark change. Next verify documentation checkpoint CI and evaluate explicit synthetic native-receipt-to-resource correlation without assuming receipt ID authenticity or importing private code. Independent review of FR-05/bundle and G0–G4 remain open. No merge or release.
