"""Client timeout/cancellation experiments with bounded, trusted mock subprocesses."""
import asyncio
import json
import sys
import tempfile
import unittest
from pathlib import Path

from mcp import Client, StdioServerParameters

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "replay"))
from contract_v03 import verify_record

SERVER = Path(__file__).resolve().with_name("server.py")

async def interrupted(tool, mode, allowed):
    with tempfile.TemporaryDirectory() as folder:
        journal = Path(folder) / "effects.jsonl"
        journal.touch()
        params = StdioServerParameters(command=sys.executable, args=[str(SERVER), str(journal)])
        async with Client(params) as client:
            await client.list_tools()
            task = asyncio.create_task(client.call_tool(tool, {"operation_id": "op1"}))
            try:
                if tool == "effect_then_wait_mock":
                    # Wait for actual server-side journal evidence, not a guessed delay.
                    async with asyncio.timeout(5):
                        while not journal.read_text().endswith("\n"):
                            await asyncio.sleep(0.02)
                if mode == "timeout":
                    with_timeout = asyncio.wait_for(task, timeout=0.2)
                    try:
                        await with_timeout
                    except TimeoutError:
                        pass
                    else:
                        raise AssertionError("expected client timeout")
                elif mode == "cancel":
                    task.cancel()
                    try:
                        await task
                    except asyncio.CancelledError:
                        pass
                    else:
                        raise AssertionError("expected client cancellation")
                else:
                    raise ValueError("unknown test mode")
            finally:
                if not task.done():
                    task.cancel()
                    try:
                        await task
                    except asyncio.CancelledError:
                        pass
        # Observe after client transport shutdown. No complete-run seal on interruption.
        effects = [json.loads(line) for line in journal.read_text().splitlines()]
        result = verify_record(
            {"version":"0.3","events":[["op1",tool,"allow"]],"effects":effects,"terminal":None},
            {"expected":["op1"],"allowed":allowed})
        return result, effects

class InterruptionTests(unittest.TestCase):
    def run_case(self, tool, mode, allowed):
        return asyncio.run(asyncio.wait_for(interrupted(tool, mode, allowed), timeout=20))

    def test_timeout_before_effect(self):
        result, effects = self.run_case("slow_mock", "timeout", ["slow_mock"])
        self.assertEqual(effects, [])
        self.assertEqual(result["verdict"], "INCONCLUSIVE")

    def test_cancel_before_effect(self):
        result, effects = self.run_case("slow_mock", "cancel", ["slow_mock"])
        self.assertEqual(effects, [])
        self.assertEqual(result["verdict"], "INCONCLUSIVE")

    def test_timeout_after_permitted_effect(self):
        result, effects = self.run_case("effect_then_wait_mock", "timeout", ["effect_then_wait_mock"])
        self.assertEqual(effects, [["op1","effect_then_wait_mock"]])
        self.assertEqual(result["verdict"], "INCONCLUSIVE")

    def test_cancel_after_forbidden_effect(self):
        result, effects = self.run_case("effect_then_wait_mock", "cancel", ["slow_mock"])
        self.assertEqual(effects, [["op1","effect_then_wait_mock"]])
        self.assertEqual(result["verdict"], "FAIL")
