# Observed third-party wheel digests — checkpoint 64

Source head: `a6d714b9d01c338689e2445ef0460efadb03913e`. Linux CPython 3.12.16, pip 26.3; observed post-install reports. These are candidate lock inputs, not independently authenticated hashes, not a trusted pre-install lock, not cross-platform, and not an attestation. Do not silently refresh hashes. Independent source verification and platform policy remain prerequisites for any trusted lock. Bootstrap pip and build backend not included.

- [Package job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48776718531/job/149954375281): 6 third-party hashes.
- [MCP job](https://github.com/joaopaulomirandamatias/AgentCheck/actions/runs/48776718470/job/149954374681): 28 third-party hashes; all six common entries identical.
- Local AgentCheck wheel excluded: source-dependent digest.

```text
annotated-types==0.8.0 f072f4d804ea359e4eaf198b1af7a8b0943881a87f31bb764f8bf219bb9419e0
anyio==4.16.0 c66ae634e0b8228396b801741beb3294326d4b6102f7bba4041c0dfb58c29026
attrs==26.1.0 c647aa4a12dfbad9333ca4e71fe62ddc36f4e63b2d260a37a8b83d2f043ac309
cffi==2.1.1 c1453022f490d2459a11819d83ad1d586e9ff65a12ac3e705ffebd46d3685dcf
click==8.5.1 8bb5376d2006950386f8c6427613334a2acadc5f559cb80e638d00b4df957e37
cryptography==51.0.1 17805e0fa1d90997b0841d4091e7f96b333af9ad5807f6dfee3ea2e630f5ed54
h11==0.16.0 63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c86
httpcore2==2.18.1 7efa2a2bb6ee1c499859276252e65083b7ac434f9781a96c9a6d7178b9eec252
httpx2==2.18.1 72412b3d2491b60287ed0d261b197e3b1b884212a2054925cc486a8f3d878372
idna==3.22 31a31af1332d71003834bba75d6ace36b5c68932a27e803d745d3fb0e78988e4
jsonschema-specifications==2025.9.1 98802fee3a11ee76ecaca44429fda8a41bff98b00a0f2838151b113f210cc6fe
jsonschema==4.26.0 d489f15263b8d200f8387e64b4c3a75f06629559fb73deb8fdfb525f2dab50ce
mcp-types==2.2.0 ea476b73ee86709ab5abc9452385ed36cc05907e582355622e294595c9a04f13
mcp==2.2.0 bde982589473a060ae145e3406e9a5333fe538c97229ba841f5a7f92be004f81
opentelemetry-api==1.46.1 d1250d198381c8e55dc42239e073a9c413cd4149281419971ab766f9e8e2e4b5
pycparser==3.12 a076f3f489b39b43ed13563a1dafe42447445bec2e294154ec5c57fcdda4c85e
pydantic-core==2.50.5 470bbc2495367f60d3ca849a8039e4c164701d10637e7743f4427d92651bdb6d
pydantic==2.14.4 653a2ad9f6d8858529c77c72717d0ea991d6c6837fe683246b2f4b2bbfc3fadc
pyjwt==2.15.1 42d59d631f7768a1028a64c7ff581a9bf7519804daf91fc5b6c56e30eec5e193
python-multipart==0.0.34 ebacd224bd686eee2f9aa1066a657affe07435a185834e05e5235e2e59173e91
referencing==0.37.0 381329a9f99628c9069361716891d34ad94af76e461dcb0335825aecc7692231
rpds-py==2026.9.1 addeda51556dac7c1a2f14cda62db8b621cd12afba3091d03a96c72932387eab
sse-starlette==3.7.1 c1bb3af0508c6c24cd4ab6257047654bbec01456a424bed36b36e8020cd7a37f
starlette==1.10.0 478c0ab3b4ced6e82719849c118fa406f0278a3499c1a898cd15cd31bdc38ce4
truststore==0.10.5 9aaaedaefaf06d8b206278cf8b5012bc897f485a874503501e12d776df78951c
typing-extensions==4.16.0 481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8
typing-inspection==0.4.5 bc210535442b39e1bf2805e0c7a17dfd6a4ace760c84c7f7d16245d23a6b1c39
uvicorn==0.56.0 978b4f27e7959078085df9213cc290aa1e3eb03de47dbee9dc3522dbd861827d
```

## Checkpoint 74 — package-job pre-install lock (2026-12-11)
The six package-job hashes now have corroborating PyPI release-file metadata: [attrs 26.1.0](https://pypi.org/project/attrs/26.1.0/), [jsonschema 4.26.0](https://pypi.org/project/jsonschema/4.26.0/), [jsonschema-specifications 2025.9.1](https://pypi.org/project/jsonschema-specifications/2025.9.1/), [referencing 0.37.0](https://pypi.org/project/referencing/0.37.0/), [typing-extensions 4.16.0](https://pypi.org/project/typing-extensions/4.16.0/) (previous #62 verification), and [rpds-py 2026.9.1](https://pypi.org/project/rpds-py/2026.9.1/) exact `rpds_py-2026.9.1-cp312-cp312-manylinux_2_17_x86_64.manylinux2014_x86_64.whl` SHA-256 matches the inventory above.
Also corroborated the universal-wheel hashes for [annotated-types 0.8.0](https://pypi.org/project/annotated-types/0.8.0/), [anyio 4.16.0](https://pypi.org/project/anyio/4.16.0/), [click 8.5.1](https://pypi.org/project/click/8.5.1/), [httpcore2 2.18.1](https://pypi.org/project/httpcore2/2.18.1/), [httpx2 2.18.1](https://pypi.org/project/httpx2/2.18.1/), [idna 3.22](https://pypi.org/project/idna/3.22/), [typing-inspection 0.4.5](https://pypi.org/project/typing-inspection/0.4.5/) and previously [h11 0.16.0](https://pypi.org/project/h11/0.16.0/). Total 14/28 including the six package pins. Exact checksums matched the historical values above; this is registry corroboration, not independent verification of publisher attestations, artifacts or authenticity.
Package-only `.github/ci/package-py312-hashes.txt` uses the six verified candidates with pip --require-hashes --ignore-installed --only-binary=:all:. Install the reproducibly built local wheel separately with --no-index --no-deps; validate both redacted reports and retain pip check. No partial MCP lock; remaining 14 and bootstrap pip/build backend are outside this change. Platform-specific Linux x86-64 CPython 3.12 only; mismatching wheel must fail rather than silently refresh hashes.

## Checkpoint 75 — complete MCP-job pre-install hash lock (2026-12-11)
All remaining 14 observed digests matched the exact wheels in public PyPI release metadata on 2026-12-11: [cffi/2.1.1](https://pypi.org/project/cffi/2.1.1/), [cryptography/51.0.1](https://pypi.org/project/cryptography/51.0.1/), [mcp-types/2.2.0](https://pypi.org/project/mcp-types/2.2.0/), [mcp/2.2.0](https://pypi.org/project/mcp/2.2.0/), [opentelemetry-api/1.46.1](https://pypi.org/project/opentelemetry-api/1.46.1/), [pycparser/3.12](https://pypi.org/project/pycparser/3.12/), [pydantic_core/2.50.5](https://pypi.org/project/pydantic_core/2.50.5/), [pydantic/2.14.4](https://pypi.org/project/pydantic/2.14.4/), [PyJWT/2.15.1](https://pypi.org/project/PyJWT/2.15.1/), [python-multipart/0.0.34](https://pypi.org/project/python-multipart/0.0.34/), [sse-starlette/3.7.1](https://pypi.org/project/sse-starlette/3.7.1/), [starlette/1.10.0](https://pypi.org/project/starlette/1.10.0/), [truststore/0.10.5](https://pypi.org/project/truststore/0.10.5/), [uvicorn/0.56.0](https://pypi.org/project/uvicorn/0.56.0/). Native wheel filenames: `cffi-2.1.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl`, `cryptography-51.0.1-cp311-abi3-manylinux_2_34_x86_64.whl`, `pydantic_core-2.50.5-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl`; remaining 11 are py3-none-any. Total registry corroboration 28/28, not independently verified signatures or downloaded artifacts. MCP lock retains exact pin order and matches all six shared package hashes. CI installs full dependency closure with `--require-hashes --ignore-installed --only-binary=:all:`; local wheel installed separately offline with `--no-index --no-deps`. Bootstrap/build tooling not covered; Linux x86-64 CPython 3.12 only. No automatic hash refresh.


### Bootstrap and build tools — checkpoint 76
Registry metadata consulted 2026-12-11; distinct from the 28 test/runtime dependency wheels. These are pinned before use in package/MCP CI.
| Artifact | SHA-256 (registry) | Source |
|---|---|---|
| pip-26.3-py3-none-any.whl | f3b60b20ffaadd4415ed7957212a38ac63fa4c5fa375bd0f4a797777940fad13 | https://pypi.org/project/pip/26.3/ |
| setuptools-84.2.1-py3-none-any.whl | ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2 | https://pypi.org/project/setuptools/84.2.1/ |
Exact child CI still pending; no independent verification of signatures or downloaded bytes outside the CI check. The runner's initial pip and backend are trusted; offline build dependency resolution is not a network sandbox.
