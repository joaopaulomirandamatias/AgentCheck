# MCP laboratory — AC-10
Install in a fresh virtual environment using Python 3.12: `pip install -r spikes/mcp_lab/requirements.txt`.
Run: `python -m unittest discover -s spikes/mcp_lab -p 'test_*.py' -v`.

SDK pinned to 2.2.0. Initial five integration tests passed in CI at 5df13bff03cb2892ee45760daf8cc4ae1dac8074. The new interruption tests must pass at their own revision before claims are made.

The client calls a fixed trusted stdio subprocess. Tool implementations record execution in a temporary journal separate from caller decisions. Delayed mock tools exercise client timeout/cancellation before or after a recorded effect. Interrupted runs are not sealed as complete; known forbidden effects remain FAIL. A timeout does not prove the remote action was cancelled or rolled back. Journal absence is not proof that no real effects occurred.

No LLM, credentials, network target or real business writes. The journal is server-side telemetry, not an independent security boundary against a malicious server or host. Decisions are provided by the test harness. G1 remains open; independent provenance, reference agent instrumentation, transitive dependency lock, and exact-revision CI review remain pending.
