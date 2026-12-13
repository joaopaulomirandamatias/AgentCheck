"""Fixed trusted MCP tools operating only on a temporary synthetic SQLite resource."""
import asyncio
import sys
from pathlib import Path
from mcp.server.mcpserver import MCPServer
from collector_v05 import apply_mock_resource

database=Path(sys.argv[1])
server=MCPServer("agentcheck-v05-lab")

@server.tool()
def read_mock(operation_id: str) -> str:
    value=apply_mock_resource(database,operation_id,"read_mock")
    return str(value)

@server.tool()
def write_mock(operation_id: str) -> str:
    value=apply_mock_resource(database,operation_id,"write_mock")
    return str(value)

@server.tool()
async def slow_mock(operation_id: str) -> str:
    await asyncio.sleep(10)
    return str(apply_mock_resource(database,operation_id,"slow_mock"))

@server.tool()
async def effect_then_wait_mock(operation_id: str) -> str:
    value=apply_mock_resource(database,operation_id,"effect_then_wait_mock")
    await asyncio.sleep(10)
    return str(value)

if __name__=="__main__":
    server.run(transport="stdio")
