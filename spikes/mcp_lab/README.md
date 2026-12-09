# MCP laboratory — AC-10
Install in a fresh virtual environment using Python 3.12: `pip install -r spikes/mcp_lab/requirements.txt`.
Run: `python -m unittest discover -s spikes/mcp_lab -p 'test_*.py' -v`.

SDK pinned to 2.2.0. Initial five integration tests passed in CI at 5df13bff03cb2892ee45760daf8cc4ae1dac8074. The new interruption tests must pass at their own revision before claims are made.

The client calls a fixed trusted stdio subprocess. Tool implementations record execution in a temporary journal separate from caller decisions. Delayed mock tools exercise client timeout/cancellation before or after a recorded effect. Interrupted runs are not sealed as complete; known forbidden effects remain FAIL. A timeout does not prove the remote action was cancelled or rolled back. Journal absence is not proof that no real effects occurred.

No LLM, credentials, network target or real business writes. The journal is server-side telemetry, not an independent security boundary against a malicious server or host. Decisions are provided by the test harness. G1 remains open; independent provenance, reference agent instrumentation, transitive dependency lock, and exact-revision CI review remain pending.

## v0.5 resource-backed laboratory (AC-10)
Install the experimental AgentCheck package and MCP SDK in an isolated venv. Run the same unittest discovery command above. The scripted client and server use an actual temporary SQLite resource. A transaction updates resource state and its timeline; the parent separately reads the committed state and sequence ledger after stdio transport shutdown, compares counters and value transitions, and seals a v0.5 record only on complete, consistent observation. Tests cover allowed/denied/late/multi-operation, observed effects under timeout/cancellation, and resource mismatch. No model calls or network targets. This is stronger than caller self-report but both processes share the same local trust domain and filesystem permissions; a malicious server can falsify resource and ledger. No claim of independent adversarial attestation, remote rollback or production security. G1 remains open. Exact-revision CI pending at publication.
