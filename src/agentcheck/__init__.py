"""Experimental local evidence verifier; no production assurance claim."""
from .temporal import evaluate
from .contract_v05 import verify_v05
__version__ = "0.1.0a3"
__all__ = ["evaluate", "verify_v05"]
