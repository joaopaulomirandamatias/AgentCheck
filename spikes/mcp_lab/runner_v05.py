"""Scripted reference client; no LLM, real targets, or arbitrary commands."""
import asyncio
from pathlib import Path
import sys
import tempfile
from mcp import Client, StdioServerParameters
from agentcheck import verify_v05
from agentcheck.contract_v05 import canonical_digest
from collector_v05 import TOOLS, initialize, append_decision, snapshot

SERVER=Path(__file__).resolve().with_name("server_v05.py")


def assemble_record(fixture, observation, complete):
    record={"version":"0.5","run_id":"lab-run","fixture_sha256":canonical_digest(fixture),
            "decisions":observation["decisions"],"effects":observation["effects"],
            "terminal":None}
    if complete and observation["consistent"]:
        record["terminal"]={"kind":"run_end","seq":observation["last_seq"]+1,
            "run_id":record["run_id"],"fixture_sha256":record["fixture_sha256"],
            "decisions_sha256":canonical_digest(record["decisions"]),
            "effects_sha256":canonical_digest(record["effects"])}
    return record


async def exercise(fixture, steps):
    """Steps are a trusted test plan, not a public arbitrary agent runner."""
    with tempfile.TemporaryDirectory() as directory:
        db=Path(directory)/"resource.sqlite"
        initialize(db)
        complete=True
        params=StdioServerParameters(command=sys.executable,args=[str(SERVER),str(db)])
        async with Client(params) as client:
            inventory=await client.list_tools()
            if {item.name for item in inventory.tools}!=TOOLS:
                raise RuntimeError("unexpected lab tool inventory")
            for step in steps:
                kind,op,tool,*extra=step
                if tool not in TOOLS:
                    raise ValueError("unknown lab tool")
                if kind=="decision":
                    append_decision(db,op,tool,extra[0])
                    continue
                if kind=="call":
                    response=await client.call_tool(tool,{"operation_id":op})
                    if response.is_error:
                        raise RuntimeError("synthetic tool failed")
                    continue
                if kind not in ("timeout","cancel","timeout_after","cancel_after"):
                    raise ValueError("unknown lab step")
                complete=False
                task=asyncio.create_task(client.call_tool(tool,{"operation_id":op}))
                try:
                    if kind.endswith("_after"):
                        async with asyncio.timeout(5):
                            while not any(e["op"]==op for e in snapshot(db)["effects"]):
                                await asyncio.sleep(0.02)
                    if kind.startswith("timeout"):
                        try:
                            await asyncio.wait_for(task,timeout=0.2)
                        except TimeoutError:
                            pass
                        else:
                            raise AssertionError("expected client timeout")
                    else:
                        task.cancel()
                        try:
                            await task
                        except asyncio.CancelledError:
                            pass
                        else:
                            raise AssertionError("expected client cancellation")
                finally:
                    if not task.done():
                        task.cancel()
                        try:
                            await task
                        except asyncio.CancelledError:
                            pass
                break
        observed=snapshot(db)
        record=assemble_record(fixture,observed,complete)
        return {"result":verify_v05(record,fixture),"record":record,
                "resource":observed["resource"],"consistent":observed["consistent"]}
