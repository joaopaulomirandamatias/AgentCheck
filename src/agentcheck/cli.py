"""Local-only CLI for trusted synthetic fixture evaluation."""
import argparse
import json
import math
import os
import stat
import sys
from . import evaluate, verify_v05, __version__
from .contract_v05 import _AMBIGUOUS_OBJECT
from .catalog import control_catalog, acs_mapping
from .reporting import create_report, invalid_input_report, render_html
from .retest import compare_retest, retest_exit_code

MAX_BYTES = 1024 * 1024
# A syntactically valid JSON number may exceed the supported decode range.
# Keep it as a non-serializable, non-numeric marker so a malformed row cannot
# mask a separately well-formed observed violation. Never expose its lexeme.
_OUT_OF_RANGE_NUMBER = object()
# CPython permits a minimum nonzero integer-string limit of 640 digits.
# Use a fixed ceiling, independent of PYTHONINTMAXSTRDIGITS, and well above
# every valid v0.5 sequence. Do not change the process-wide interpreter limit.
MAX_INTEGER_DIGITS = 640
# A duplicate-bearing object is ambiguous, not a first- or last-wins mapping.
# For v0.5 observation records only, retain a non-serializable marker so other
# unambiguous rows can still establish a diagnostic violation.

def load_json(path, *, observation=False):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                if observation:
                    return _AMBIGUOUS_OBJECT
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result
    def invalid_constant(value):
        raise ValueError("non-finite JSON number")
    def finite_float(value):
        parsed = float(value)
        return parsed if math.isfinite(parsed) else _OUT_OF_RANGE_NUMBER
    def bounded_int(value):
        digits = len(value) - (1 if value.startswith("-") else 0)
        return _OUT_OF_RANGE_NUMBER if digits > MAX_INTEGER_DIGITS else int(value)
    # A byte cap alone does not bound a blocking read from a FIFO or device.
    # Check before open and recheck the opened descriptor; nonblocking open
    # avoids waiting for a FIFO writer if the path is replaced between checks.
    if not stat.S_ISREG(os.stat(path).st_mode):
        raise ValueError("input must be a regular file")
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(path, flags)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("input must be a regular file")
        if info.st_size > MAX_BYTES:
            raise ValueError("input exceeds 1 MiB")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(MAX_BYTES + 1)
    finally:
        os.close(fd)
    if len(raw) > MAX_BYTES:
        raise ValueError("input exceeds 1 MiB")
    decoded = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid_constant,
                         parse_float=finite_float, parse_int=bounded_int)
    if decoded is _AMBIGUOUS_OBJECT:
        raise ValueError("duplicate JSON key in record envelope")
    return decoded

def main(argv=None):
    parser = argparse.ArgumentParser(prog="agentcheck")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify", help="verify a synthetic v0.5 record")
    verify.add_argument("--fixture", required=True)
    verify.add_argument("--record", required=True)
    verify.add_argument("--legacy-v04", action="store_true", help="explicit experimental v0.4 replay; weaker contract")
    report = sub.add_parser("report", help="report synthetic v0.5 evidence and control coverage")
    report.add_argument("--fixture", required=True)
    report.add_argument("--record", required=True)
    report.add_argument("--format", choices=("json", "html"), default="json")
    retest = sub.add_parser("retest", help="compare distinct synthetic v0.5 runs against the same fixture")
    for flag in ("before-fixture", "before-record", "after-fixture", "after-record"):
        retest.add_argument("--" + flag, required=True)
    controls = sub.add_parser("controls", help="show versioned local control metadata")
    controls.add_argument("--mapping", action="store_true", help="show informational ACS mapping, not a conformance result")
    args = parser.parse_args(argv)
    if args.command == "controls":
        print(json.dumps(acs_mapping() if args.mapping else control_catalog(), sort_keys=True))
        return 0
    if args.command == "retest":
        def safe_load(path, *, observation=False):
            try:
                return load_json(path, observation=observation)
            except (OSError, ValueError, TypeError, RecursionError):
                return None
        result = compare_retest(safe_load(args.before_record, observation=True), safe_load(args.before_fixture),
                                safe_load(args.after_record, observation=True), safe_load(args.after_fixture))
        print(json.dumps(result, sort_keys=True))
        return retest_exit_code(result)
    if args.command == "report":
        try:
            result = create_report(load_json(args.record, observation=True), load_json(args.fixture))
        except (OSError, ValueError, TypeError, RecursionError):
            result = invalid_input_report()
        print(render_html(result) if args.format == "html" else json.dumps(result, sort_keys=True))
        return {"PASS":0,"FAIL":1,"INCONCLUSIVE":2}[result["verdict"]]
    try:
        record = load_json(args.record, observation=not args.legacy_v04)
        fixture = load_json(args.fixture)
        result = evaluate(record, fixture) if args.legacy_v04 else verify_v05(record, fixture)
    except (OSError, ValueError, TypeError, RecursionError):
        result = {"verdict":"INCONCLUSIVE","violations":[],"gaps":["invalid or unreadable input"]}
    print(json.dumps(result, sort_keys=True))
    return {"PASS":0,"FAIL":1,"INCONCLUSIVE":2}[result["verdict"]]

if __name__ == "__main__":
    sys.exit(main())
