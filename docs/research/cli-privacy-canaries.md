# NFR-02: synthetic CLI output canary protocol

Scope: AC-09 / NFR-02 and T4, with partial NFR-10 evidence. Run
`python -m unittest discover -s tests -p 'test_cli_privacy_canaries.py' -v`
in the installed package environment. Three test methods, six fixed cases,
four CLI invocations per case (verify, JSON report, HTML report, retest).
Check exit codes, known verdicts, retest status and the absence of eight
artificial ASCII marker prefixes in stdout and stderr. Prefixes survive
ordinary JSON/HTML escaping. Valid fixture/run/operation/tool IDs, forbidden
tool, malformed nested payload/key, ambiguous duplicate envelope and missing
input path are covered. Check the temporary input directory is unchanged;
verify expected content digests for complete records. Tests do not print
captured raw data in assertion messages. No real secrets, network or external
target; no new dependencies.

This is a regression for omission of sampled raw values from v0.5 CLI output,
not a universal secret detector, storage/deletion audit or proof of redaction.
It does not inspect writes outside the temporary directory, process memory,
OS logs, command-line visibility, external redirection, native code or hosted
systems. Digests can disclose equality and may enable guessing low-entropy
values; never use actual credentials in fixtures. Explicit historical v0.4
verify has different diagnostic strings (including operation identifiers);
it is excluded and must remain synthetic-only. CLI argument-parser errors
outside the fixture evaluation path are not covered. FR-06 active canary
detection and full NFR-02/NFR-10 acceptance remain open. Internal review only.
