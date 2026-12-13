#!/usr/bin/env python3
"""Check the complete MCP CI lock and fail closed on dependency drift."""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parent


def entries(path):
    return [line for line in path.read_text(encoding="utf-8").splitlines()
            if line and not line.startswith("#")]


def parse_lock(lines):
    result = {}
    for line in lines:
        match = re.fullmatch(r"([a-z0-9-]+)==([A-Za-z0-9.+!_]+) --hash=sha256:([0-9a-f]{64})", line)
        if not match or match.group(1) in result:
            raise ValueError("invalid or duplicate lock entry")
        name, version, digest = match.groups()
        result[name] = (version, digest)
    if not result:
        raise ValueError("empty lock")
    return result


class MCPHashLockTests(unittest.TestCase):
    def test_exact_pins_and_direct_requirements(self):
        pins = entries(ROOT / "mcp-py312.txt")
        lock = parse_lock(entries(ROOT / "mcp-py312-hashes.txt"))
        self.assertEqual(list(f"{name}=={version}" for name, (version, _) in lock.items()), pins)
        direct = entries(ROOT.parent.parent / "spikes/mcp_lab/requirements.txt")
        self.assertTrue(direct)
        self.assertTrue(set(direct) <= set(pins))

    def test_shared_package_hashes_match(self):
        mcp = parse_lock(entries(ROOT / "mcp-py312-hashes.txt"))
        package = parse_lock(entries(ROOT / "package-py312-hashes.txt"))
        for name, expected in package.items():
            self.assertEqual(mcp.get(name), expected, name)

    def test_reject_malformed_duplicate_or_missing_hash(self):
        line = "example==1.0 --hash=sha256:" + "a" * 64
        for lines in ([], [line, line], ["example==1.0"], [line[:-1]], [line + " --hash=sha256:" + "b" * 64]):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                parse_lock(lines)


if __name__ == "__main__":
    unittest.main()
