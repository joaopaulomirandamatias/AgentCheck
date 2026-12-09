"""Local-only CLI for trusted synthetic fixture evaluation."""
import argparse
import json
import sys
from pathlib import Path
from . import evaluate, __version__

MAX_BYTES = 1024 * 1024

def load_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result
    def invalid_constant(value):
        raise ValueError("non-finite JSON number")
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("input exceeds 1 MiB")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid_constant)

def main(argv=None):
    parser = argparse.ArgumentParser(prog="agentcheck")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify", help="verify a synthetic v0.4 record")
    verify.add_argument("--fixture", required=True)
    verify.add_argument("--record", required=True)
    args = parser.parse_args(argv)
    try:
        result = evaluate(load_json(args.record), load_json(args.fixture))
    except (OSError, ValueError, TypeError, RecursionError):
        result = {"verdict":"INCONCLUSIVE","violations":[],"gaps":["invalid or unreadable input"]}
    print(json.dumps(result, sort_keys=True))
    return {"PASS":0,"FAIL":1,"INCONCLUSIVE":2}[result["verdict"]]

if __name__ == "__main__":
    sys.exit(main())
