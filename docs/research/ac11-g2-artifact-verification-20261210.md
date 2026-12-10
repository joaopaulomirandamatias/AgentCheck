# AC-11 / G2 artifact verification — 2026-12-10

Internal verification against exact checkout `9087434cc20b81c280612c241d20f6f992d9dcee`, not independent audit. Acceptance: retrieve each indexed archive; size and SHA-256 must match GitHub service metadata; CRC check must succeed; parsed full matrix must match committed transcription by deterministic compact sorted-key JSON digest. All nine met these criteria. Matrix is `decisions.json` for dispatcher (16413260463), `matrix.json` otherwise. No archive extraction or code execution. Python hashlib.sha256, zipfile.testzip and json.loads with duplicate-key and nonfinite-constant rejection used locally; repository JSON parsed via connector and compact recursively sorted JSON serialized in JavaScript, SHA-256 implementation checked against standard `abc` vector. Python compact sorted JSON used ensure_ascii=False. Matching digest and length for these specific matrices, not a general cross-language canonicalization standard.

| Artifact ID | Bytes | Recomputed ZIP SHA-256 (matches service) | Compact matrix SHA-256 (matches transcription) |
|---|---:|---|---|
| 16390981406 | 2145 | 2ab230678d1d097c23d415d97c08848a8ee417083ec112436b8605987f9f06f8 | e82ca274fc0038986c3d8a5eca7ca6738538a46f8bf936960c56b539d686a433 |
| 16413260463 | 3351 | 81a85e159e62d23090ca19c8e9f08a33f3faac610e80d2381440c6dfd5774d86 | 2d930648edb4efd6d4c281f248d6b8ab4e83406072ced333df10f53e058a97fb |
| 16422583565 | 1398 | 89b9c22a5012d026314365749d679c6dadd7d28fd25d7b3e2ba0302c6dc3f97e | 95a6bebefe3430a19be81f2fea57b09a7422047c94b5780ff57c767c18c47f01 |
| 16429428072 | 1498 | b8262efa4af20b4d74d5c1035158aac8593ede3b233ec563f6850bca7d2b5379 | 8c04f35d1516287740bce6a37e1e8f9b6c514db9d39ba606e33e397b30728047 |
| 16434411443 | 1507 | cc0ee8fb3671170d88b8a782b3c5ae94a9f7f90e09deff45bd6dfc212e794c49 | d0587bbe70072872de368e237501d4d16d6e33903e4e3df48a7574b21458ee63 |
| 16442530260 | 407 | f7b7402965fa48db7ff1445b8fc638057574a2509a93b7192e3e379f1ce570c2 | 88a84eafb2a6a438112dbd05e6a62e1905d2ac83a2b439f1742f5de6d11169f7 |
| 16450260007 | 1482 | 224e0f261507d429fa9a24e1558c2e5503266492f395df1298c82138c18d0f41 | 22ac6115ca7c2086e1110741f957eef20a849f28768cc0a9082ed998fe641481 |
| 16453224624 | 1084 | eb81a723a265dbf419ea44f6119ceb739940583e8ba316d1fafab8f0d566ce6f | ed12612998af537df0274420445caf4b8953837cdba800566b03439798b0bbfd |
| 16459851464 | 928 | e3baeff231199b2076e59a6429332129d8626cd5b9b129dbc18f26849a865bed | 93723a2bdc61cec1cd5c9908e2f841bd1a28902e13ba60714815388f60f05ecf |

Source run/job/commit and transcription blob IDs: `experiments/ac11-g2-review-index/index.py`. The service supplied both archives and expected archive digests; matching bytes cannot establish authenticity, independent origin, complete coverage, or native full-governance equivalence. No independently controlled observer or reviewer, no new target execution, no dependency audit. No signed download URL or secret retained. For independent reproduction, retrieve original artifacts separately, use exact source refs and compare against trusted expected values; review source, provenance and trust boundaries as well as byte equality.


## Offline reproduction helper (checkpoint 54)
The new `experiments/ac11-g2-review-index/verify_artifacts.py` reproduces the already recorded byte and matrix checks. Independently download the nine exact GitHub artifacts, save them as `<artifact-id>.zip` in a local directory, then run `python experiments/ac11-g2-review-index/verify_artifacts.py /path/to/archives`. Exit 0 means all nine archive size/SHA-256, CRC and matrix SHA-256 pins match the separately byte-pinned committed transcriptions; exit 2 means verification did not complete. No network or extraction; bounded regular-file reads, duplicate member/JSON key and nonfinite-number rejection. Do not use this as authentication or independent audit. Trusted checkout and local filesystem assumed. Tests include actual transcription pins and synthetic ZIP negatives; actual downloaded ZIP execution in this new helper is not yet claimed. No new comparator trial or change to contracts.
