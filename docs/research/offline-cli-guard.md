# Offline CLI acceptance probe — AC-09 / NFR-06 and NFR-09

The test `tests/test_offline_cli_guard.py` runs the installed CLI in fresh
CPython processes with an audit hook registered before importing AgentCheck.
It rejects socket audit events, common Python process-launch events and
dynamic ctypes loading/symbol access. Any intercepted attempt fails the
probe with reserved test exit 97, even if application code catches the
exception. The guard does not log event arguments.

Three fixed synthetic cases (complete allow, late allow, missing terminal)
exercise verify, JSON and HTML report, and distinct-run retest; local catalog
and mapping are also checked. Expected diagnostics, verdicts and exit codes
are fixed. Two negative guard self-tests attempt socket construction and
local process launch; the hook rejects each before the underlying operation.
No remote endpoint is contacted. The parent test starts bounded child
processes, each using temporary local fixture files.

Run after installing the package:
`python -m unittest discover -s tests -p 'test_offline_cli_guard.py' -v`.

This is executable partial acceptance evidence of the offline CLI path and
zero covered Python socket/process attempts, not an OS-level network
isolation proof, malicious-code sandbox, proof of zero API calls for arbitrary
adapters, or independent audit. Startup/site customization, native code,
inherited descriptors, browser rendering and external MCP/LLM integrations
are outside the measurement. Package installation may require network access.
NFR-01 default-deny isolation and all independent acceptance gates remain open.
No runtime behavior or contract change.
