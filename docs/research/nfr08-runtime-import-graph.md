# NFR-08 — explicit static import graph

The package has no declared mandatory runtime dependencies. The package CI already checks pinned dependency installation and reproducible wheels; this complementary regression tests the explicit Python import graph of the local source package, not the wider benchmark or MCP lab.

Run from the checkout:
```sh
python -m unittest discover -s tests -p 'test_runtime_import_graph.py' -v
```

Five methods inspect source ASTs without executing the inspected modules, resolve absolute and relative module imports (including imports nested in functions and conditional branches), reject explicit unresolved internal module paths, check the external root names against the interpreter's standard-library inventory, and validate deterministic cycle detection with synthetic positive/negative graphs. A known CLI-to-verifier edge avoids a vacuous success. No product runtime or dependency changes are required.

Limitations: a source-level graph is not a dynamic import tracer, a type checker, a supply-chain audit, or proof of absence of runtime cycles through arbitrary attribute access, import hooks, implicit package initialization, or dynamic imports. Conditional/type-only imports count conservatively. The graph only resolves known submodules and does not check imported symbol existence. Standard-library name membership is not proof of provenance or lack of shadowing. Typed domain contracts and full NFR-08 acceptance remain open. Internal regression evidence only.
