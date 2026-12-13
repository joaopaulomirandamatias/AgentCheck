"""Compatibility import for historical replay experiments; canonical code in src/agentcheck/."""
from pathlib import Path
import sys

_SOURCE = str(Path(__file__).resolve().parents[2] / "src")
if _SOURCE not in sys.path:
    sys.path.insert(0, _SOURCE)

from agentcheck.contract_v03 import digest, verify_record
