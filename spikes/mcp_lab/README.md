# MCP laboratory — AC-10 initial slice
Install in a fresh virtual environment using Python 3.12: pip install -r spikes/mcp_lab/requirements.txt
Run: python -m unittest discover -s spikes/mcp_lab -p 'test_*.py' -v
SDK pinned to 2.2.0; v2 compatibility is provisional until CI executes.
The reference client makes calls to a fixed trusted stdio subprocess. The tool implementation records observed execution in a temporary journal separate from the caller's declared decisions. The verifier checks the two streams. This is a mock observer, not an independent security boundary against a malicious server or host. No LLM, credentials, external network targets or real writes beyond temporary fixture evidence. The decision is supplied by the test harness; no actual policy engine or autonomous agent yet. Cancellation and timeout evidence handling remain pending. G1 stays open.
