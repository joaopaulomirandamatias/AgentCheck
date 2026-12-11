# Core CI Python dependency version inventory

AC-09 / issue #2; partial NFR-08 reproducibility improvement. The previous workflow pinned Actions and direct test dependencies but left transitive Python package versions to the resolver. The exact prior successful revision `ed48f6cf3b7be00fdcd6318629d513ef18d2457a` installed the following inventories on hosted Ubuntu / CPython 3.12.16:

- [Package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48723418652/job/149775085793): six third-party distributions in `.github/ci/package-py312.txt`.
- [MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48723418686/job/149775085844): 28 third-party distributions in `.github/ci/mcp-py312.txt`.

The files reproduce the **observed versions**, including direct dependencies. The original direct requirements remain in the install commands, so pip still resolves and checks their compatibility. CI additionally executes `python -m pip check` and logs `python -m pip list --format=freeze` before the existing suites. The replay workflow needs no installed third-party dependency and is unchanged. The Python 3.12 selector, workflow triggers, permissions, timeouts, test commands, local installation behavior and historical experiment workflows remain unchanged.

These lists do not pin artifact hashes, the Python patch release, runner image, pip, or isolated build dependencies (the project currently specifies setuptools>=68). They do not establish a universal lockfile, hermetic/offline build, software bill of materials, upstream authenticity, vulnerability-free dependencies, or independent supply-chain audit. No new dependency version is intentionally introduced. Refresh only after reviewing upstream releases, license/security compatibility and exact CI; do not silently change historical experiment pins. Local runtime remains dependency-free. No release or gate closure.
