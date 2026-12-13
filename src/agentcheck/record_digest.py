"""Bound optional report/retest hashing of untrusted observation objects."""
import math
from typing import TypedDict

from .contract_v05 import canonical_digest

class ContentDigests(TypedDict):
    """Optional paired content digests, not authenticity evidence."""
    fixture_sha256: str
    record_sha256: str


# Conservative upper bound: one Unicode code point can require two escaped
# UTF-16 code units (12 ASCII bytes). A 1 MiB CLI input may expand in JSON.
MAX_DIGEST_BYTES = 12 * 1024 * 1024
MAX_DIGEST_NODES = 1024 * 1024
MAX_DIGEST_DEPTH = 128
MAX_INTEGER_BITS = 2127  # upper bound for the CLI's 640 decimal digits


def bounded_record_digest(record) -> str:
    """Return the usual digest, or raise ValueError for unsupported work.

    Preflight exact JSON builtin types before sorting or serializing. Count
    each occurrence (including shared references), not just unique objects.
    The depth budget also rejects cycles without an unbounded visited set.
    This is a digest work limit, not a new replay wire contract.
    """
    remaining = MAX_DIGEST_BYTES
    nodes = MAX_DIGEST_NODES

    def consume(size):
        nonlocal remaining
        remaining -= size
        if remaining < 0:
            raise ValueError("record digest budget exceeded")

    def visit(value, depth):
        nonlocal nodes
        nodes -= 1
        if nodes < 0 or depth > MAX_DIGEST_DEPTH:
            raise ValueError("record digest budget exceeded")
        kind = type(value)
        if kind is str:
            consume(2 + 12 * len(value))
        elif value is None or kind is bool:
            consume(5)
        elif kind is int:
            if value.bit_length() > MAX_INTEGER_BITS:
                raise ValueError("invalid canonical input")
            consume(len(str(value)))
        elif kind is float:
            if not math.isfinite(value):
                raise ValueError("invalid canonical input")
            consume(len(repr(value)))
        elif kind is list:
            consume(2 + len(value))
            if len(value) > nodes:
                raise ValueError("record digest budget exceeded")
            for item in value:
                visit(item, depth + 1)
        elif kind is dict:
            consume(2 + 2 * len(value))
            if 2 * len(value) > nodes:
                raise ValueError("record digest budget exceeded")
            for key, item in value.items():
                if type(key) is not str:
                    raise ValueError("invalid canonical input")
                visit(key, depth + 1)
                visit(item, depth + 1)
        else:
            raise ValueError("invalid canonical input")

    visit(record, 0)
    return canonical_digest(record)
