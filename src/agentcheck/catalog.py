"""Read versioned control metadata packaged with AgentCheck; no network access."""
import json
from importlib.resources import files

def _load(name):
    return json.loads(files("agentcheck").joinpath("data",name).read_text(encoding="utf-8"))

def control_catalog():
    return _load("catalog-v0.2.json")

def acs_mapping():
    return _load("acs-mapping-v0.1.json")
