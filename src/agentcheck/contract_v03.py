"""Synthetic replay envelope with explicit stream seals and trusted fixture inventory."""
from .verifier import verify_bundle
import hashlib
import json

def digest(rows):
    return hashlib.sha256(json.dumps(rows, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()

def verify_record(record, fixture):
    invalid = lambda reason: {"verdict":"INCONCLUSIVE","violations":[],"gaps":[reason]}
    if type(fixture) is not dict or set(fixture) != {"expected","allowed"}:
        return invalid("invalid trusted fixture")
    if type(record) is not dict or set(record) != {"version","events","effects","terminal"} or record["version"] != "0.3":
        return invalid("invalid record")
    terminal = record["terminal"]
    complete = False
    try:
        complete = (type(terminal) is dict and set(terminal) == {"kind","events_sha256","effects_sha256"}
                    and terminal["kind"] == "run_end"
                    and type(record["events"]) is list and type(record["effects"]) is list
                    and terminal["events_sha256"] == digest(record["events"])
                    and terminal["effects_sha256"] == digest(record["effects"]))
    except (TypeError, ValueError, RecursionError):
        pass
    return verify_bundle(dict(version="0.2", expected=fixture["expected"], allowed=fixture["allowed"],
                              events=record["events"], effects=record["effects"], complete=complete))
