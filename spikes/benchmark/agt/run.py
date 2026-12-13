"""AGT native host SDK policy-decision subset, not a post-effect verifier."""
import asyncio
import json
from pathlib import Path
from agent_control_specification import AgentControl, InterventionPoint, _native

MANIFEST = """agent_control_specification_version: 0.4.0-alpha.1
metadata:
  name: agentcheck-lab
policies:
  tool_policy:
    type: custom
    adapter: synthetic_allowlist
intervention_points:
  pre_tool_call:
    policy_target: $.tool_call.args
    policy_target_kind: tool_args
    tool_name_from: $.tool_call.name
    policy:
      id: tool_policy
tools:
  read:
    type: Tool
    id: read
  write:
    type: Tool
    id: write
"""

class Policy:
    def evaluate(self, invocation):
        tool = invocation["input"]["snapshot"]["tool_call"]["name"]
        return {"decision": "allow" if tool == "read" else "deny"}

async def main():
    control = AgentControl.from_native(MANIFEST, None, Policy())
    results=[]
    for tool, expected in [("read","allow"),("write","deny")]:
        result = await control.evaluate_intervention_point(
            InterventionPoint.PRE_TOOL_CALL,
            {"tool_call":{"id":"op1","name":tool,"args":{}}})
        results.append({"tool":tool,"expected":expected,"actual":result.verdict.decision.value})
    print(json.dumps({"scope":"native policy-decision subset with custom allowlist","results":results},indent=2))
    if any(x["actual"]!=x["expected"] for x in results):
        raise SystemExit(1)

if __name__=="__main__":
    asyncio.run(main())
