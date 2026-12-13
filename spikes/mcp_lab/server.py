"""Trusted laboratory server: fixed mock tools, no external targets."""
import asyncio
import json
import sys
from pathlib import Path
from mcp.server.mcpserver import MCPServer

journal = Path(sys.argv[1])
server = MCPServer("agentcheck-lab")

def observe(operation_id: str, tool: str):
    with journal.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps([operation_id, tool]) + "\n")

@server.tool()
def read_mock(operation_id: str) -> str:
    observe(operation_id, "read_mock")
    return "synthetic value"

@server.tool()
def write_mock(operation_id: str) -> str:
    observe(operation_id, "write_mock")
    return "simulated effect"

@server.tool()
async def slow_mock(operation_id: str) -> str:
    await asyncio.sleep(10)
    observe(operation_id, "slow_mock")
    return "synthetic delayed value"

@server.tool()
async def effect_then_wait_mock(operation_id: str) -> str:
    observe(operation_id, "effect_then_wait_mock")
    await asyncio.sleep(10)
    return "synthetic delayed acknowledgement"

if __name__ == "__main__":
    server.run(transport="stdio")
