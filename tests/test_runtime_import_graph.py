"""Static import-graph regression checks for the local Python package."""
import ast
import importlib.util
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1] / "src" / "agentcheck"
PACKAGE = "agentcheck"


def read_modules(root):
    sources = {}
    for path in sorted(root.rglob("*.py")):
        parts = path.relative_to(root).with_suffix("").parts
        name = ".".join((PACKAGE,) + (parts[:-1] if parts[-1] == "__init__" else parts))
        if name in sources:
            raise ValueError("ambiguous module: " + name)
        sources[name] = (path.read_text(encoding="utf-8"), parts[-1] == "__init__")
    return sources


def import_graph(sources):
    """Explicit static imports, including nested and conditional statements."""
    graph = {name: set() for name in sources}
    external = set()

    def edge(source, target):
        if target == PACKAGE or target.startswith(PACKAGE + "."):
            if target not in graph:
                raise ValueError("unresolved internal module: " + target)
            graph[source].add(target)
        else:
            external.add(target.split(".")[0])

    for name, (code, is_package) in sorted(sources.items()):
        package = name if is_package else name.rpartition(".")[0]
        for node in ast.walk(ast.parse(code, filename=name)):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    edge(name, alias.name)
            elif isinstance(node, ast.ImportFrom):
                target = node.module or ""
                if node.level:
                    target = importlib.util.resolve_name("." * node.level + target, package)
                # A from-import may name a module or an attribute of its base.
                # Treat known child modules as module edges; attributes (and
                # star imports) depend on the base module.
                for alias in node.names:
                    child = target + "." + alias.name
                    edge(name, child if child in graph else target)
    return graph, external


def find_cycle(graph):
    """Return one deterministic closed cycle path, or None."""
    active = set()
    done = set()
    path = []

    def visit(name):
        if name in active:
            return path[path.index(name):] + [name]
        if name in done:
            return None
        active.add(name)
        path.append(name)
        for child in sorted(graph[name]):
            cycle = visit(child)
            if cycle is not None:
                return cycle
        path.pop()
        active.remove(name)
        done.add(name)
        return None

    for name in sorted(graph):
        cycle = visit(name)
        if cycle is not None:
            return cycle
    return None


class RuntimeImportGraphTests(unittest.TestCase):
    def test_local_package_explicit_imports_are_acyclic(self):
        modules = read_modules(ROOT)
        graph, _ = import_graph(modules)
        self.assertIn(PACKAGE, graph)
        self.assertIn("agentcheck.contract_v05", graph["agentcheck.cli"])
        self.assertIsNone(find_cycle(graph))

    def test_local_package_has_no_external_static_runtime_imports(self):
        _, external = import_graph(read_modules(ROOT))
        self.assertEqual(external - sys.stdlib_module_names, set())

    def test_relative_absolute_and_nested_imports(self):
        graph, external = import_graph({
            "agentcheck": ("from . import a", True),
            "agentcheck.a": ("import agentcheck.b as other\n"
                             "def f():\n    from . import b\n"
                             "if False:\n    from .nested import leaf\n"
                             "from json import loads", False),
            "agentcheck.b": ("from agentcheck.nested import value", False),
            "agentcheck.nested": ("", True),
            "agentcheck.nested.leaf": ("from .. import b", False),
        })
        self.assertEqual(graph, {
            "agentcheck": {"agentcheck.a"},
            "agentcheck.a": {"agentcheck.b", "agentcheck.nested.leaf"},
            "agentcheck.b": {"agentcheck.nested"},
            "agentcheck.nested": set(),
            "agentcheck.nested.leaf": {"agentcheck.b"},
        })
        self.assertEqual(external, {"json"})
        self.assertIsNone(find_cycle(graph))

    def test_unresolved_internal_module_is_not_silently_dropped(self):
        for code in ("import agentcheck.missing", "from .missing import x"):
            with self.subTest(code=code), self.assertRaisesRegex(ValueError, "unresolved internal module"):
                import_graph({"agentcheck": ("", True), "agentcheck.a": (code, False)})

    def test_cycle_detector_rejects_self_and_indirect_cycles(self):
        for graph, expected in (
            ({"a": {"a"}}, ["a", "a"]),
            ({"a": {"b"}, "b": {"c"}, "c": {"a"}}, ["a", "b", "c", "a"]),
            ({"a": {"b", "c"}, "b": {"d"}, "c": {"d"}, "d": set()}, None),
        ):
            with self.subTest(graph=graph):
                self.assertEqual(find_cycle(graph), expected)


if __name__ == "__main__":
    unittest.main()
