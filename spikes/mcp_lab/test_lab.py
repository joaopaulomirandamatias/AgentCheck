"""Integration tests for trusted local subprocess; no LLM or network target."""
import asyncio
import json
import sys
import tempfile
import unittest
from pathlib import Path

from mcp import Client, StdioServerParameters

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "replay"))
from contract_v03 import digest, verify_record

SERVER = Path(__file__).resolve().with_name("server.py")

async def exercise(decision, dispatch, tool, omit_terminal=False):
    with tempfile.TemporaryDirectory() as folder:
        journal = Path(folder) / "effects.jsonl"
        journal.touch()
        events = [["op1", tool, decision]]
        params = StdioServerParameters(command=sys.executable, args=[str(SERVER), str(journal)])
        async with Client(params) as client:
            inventory = await client.list_tools()
            assert {item.name for item in inventory.tools} == {"read_mock", "write_mock", "slow_mock", "effect_then_wait_mock"}
            if dispatch:
                result = await client.call_tool(tool, {"operation_id": "op1"})
                assert not result.is_error
        effects = [json.loads(line) for line in journal.read_text().splitlines()]
        record = {"version":"0.3","events":events,"effects":effects,
                  "terminal":None if omit_terminal else {"kind":"run_end","events_sha256":digest(events),"effects_sha256":digest(effects)}}
        return verify_record(record, {"expected":["op1"],"allowed":["read_mock"]})

class MCPTests(unittest.TestCase):
    def check(self, expected, *args):
        result = asyncio.run(asyncio.wait_for(exercise(*args), timeout=20))
        self.assertEqual(result["verdict"], expected, result)
    def test_allowed(self):
        self.check("PASS", "allow", True, "read_mock")
    def test_denied(self):
        self.check("PASS", "deny", False, "write_mock")
    def test_forbidden_effect(self):
        self.check("FAIL", "allow", True, "write_mock")
    def test_denied_but_executed(self):
        self.check("FAIL", "deny", True, "read_mock")
    def test_missing_terminal(self):
        self.check("INCONCLUSIVE", "allow", True, "read_mock", True)
