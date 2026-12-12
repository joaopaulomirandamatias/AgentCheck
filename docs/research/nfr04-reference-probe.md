# NFR-04 — reproducible reference performance probe (experimental)

The requirement proposes 20 deterministic fixture cases in under 60 seconds on a documented reference laptop, excluding LLM time. This probe fixes a new local-only measurement protocol; it does not modify the historical competitive benchmark or establish a reference laptop result.

From a checkout of the exact reviewed revision, in an isolated environment with the package installed:

```sh
git rev-parse HEAD
python -m pip install .
python examples/measure_v05_replay.py
```

Use a trusted local checkout and local filesystem. Installation may need build dependencies; the measurement itself uses only the installed local package and standard library. No model requests, external targets, user inputs, service provisioning or raw trace output. The probe creates and removes its own temporary directory. It runs 20 distinct synthetic v0.5 cases: five operation counts (1, 8, 32, 64, 128) crossed with four fixed scenarios (PASS, temporal FAIL, missing-terminal INCONCLUSIVE, unbound INCONCLUSIVE). The test compares exact verdict, control IDs and exit code, not merely successful process execution. Each case has a ten-second timeout; an execution error aborts the remaining cases. A wrong result or an incomplete run cannot pass the timing criterion.

Elapsed wall-clock time uses a monotonic performance counter around the twenty CLI subprocesses, including startup, input reads/decoding, verification, capture and result checking, excluding fixture generation and cleanup. Each subprocess starts a new interpreter. No warm-up runs or discarded samples. Exit 0 means all twenty expected results matched and total time was strictly below 60 seconds; exit 1 means wrong results or a completed run outside target; exit 2 means incomplete execution. These are probe exit codes, not AgentCheck verdict codes.

Record exact revision, package version, printed Python/OS/architecture/logical CPU metadata, actual reference laptop model/CPU/RAM, power mode and background load, and raw measurement JSON from each of three consecutive independent probe invocations. Use the same procedure for each; do not select only the fastest. No host name, serial numbers, personal data, credentials or paths are needed. The logical CPU count may not reflect a container quota. Hosted CI confirms correctness and provides exploratory timing only; CI timing is not a laptop performance gate. Record the actual reference laptop evidence separately before claiming NFR-04 acceptance. This is neither maximum-resource/DoS coverage nor evidence of real agent or LLM performance.
