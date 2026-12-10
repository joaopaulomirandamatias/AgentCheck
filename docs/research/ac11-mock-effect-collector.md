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
