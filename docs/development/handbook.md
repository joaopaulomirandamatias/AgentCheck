# Engineering handbook
## Workflow
Specify -> ADR if cross-cutting -> failing acceptance test -> minimal implementation -> test -> evidence -> review -> release. Use feature branches and small PRs; protect main with checks once configured. Conventional commit prefixes docs/feat/fix/test/refactor. No force push.
## Practices
Python type annotations and explicit domain types; Pydantic or equivalent validation candidate; pytest, Ruff, mypy, locked dependencies; pure policy functions; dependency injection for clock/runner. Avoid framework coupling and premature services. Do not log tokens or model reasoning. Distinguish observable traces from inferred explanations.
## Test pyramid
Unit tests for predicate boundaries and deny precedence; contract tests for schema/version errors; integration tests with mock MCP; deterministic replay; limited stochastic evaluation opt-in; negative tests for incomplete traces, cancellation and unsafe scope. Coverage target 90% for policy core; coverage alone does not establish correctness.
## Documentation
English technical source, clear status and last reviewed date. Each ADR records context, decision, alternatives, consequences and validation. ADR supersession links both records. Public docs contain no private source content or secrets.
## Release checklist
Review rights and dependency licenses; run CI at exact SHA; verify report artifacts; update changelog; build installable package; publish only after approval. Security reports handled privately.
