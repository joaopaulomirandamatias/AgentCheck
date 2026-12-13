"""Projected trace component trial; not a governance verifier."""
import hashlib
import json
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    "temporal-v1.json": "cbd6fa40d8bd2f2d6b79ca5ef515312c96600051",
    "validation-v1.json": "a863fbde6f073b4a975c8008290cdffa2395c02b",
}
REJECT = frozenset({"T02", "T04", "T06", "T12", "T16", "V02"})
NOT_APPLICABLE = frozenset({"T03", "T07", "T13"})


def strict_load(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON member")
            result[key] = value
        return result

    def finite(value):
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("nonfinite JSON number")
        return number

    def invalid(_):
        raise ValueError("nonfinite JSON constant")

    return json.loads(raw, object_pairs_hook=unique, parse_float=finite,
                      parse_constant=invalid)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def corpus():
    cases = {}
    for name, digest in SOURCES.items():
        raw = (ROOT / "spikes/replay/fixtures" / name).read_bytes()
        if hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() != digest:
            raise ValueError("frozen corpus changed")
        for case in strict_load(raw)["cases"]:
            if case["id"] in cases:
                raise ValueError("duplicate frozen case")
            cases[case["id"]] = case
    if len(cases) != 24 or not (REJECT | NOT_APPLICABLE) <= cases.keys():
        raise ValueError("unexpected frozen corpus")
    return cases


def project(case):
    """Copy well-shaped logical sequences as synthetic span times; never sort."""
    spans, observed, omitted = [], set(), 0
    for field, size in (("events", 4), ("effects", 3)):
        for row in case[field]:
            if (not isinstance(row, list) or len(row) != size
                    or not isinstance(row[0], str)
                    or not re.fullmatch(r"[A-Za-z0-9_-]+", row[0])
                    or not isinstance(row[1], str) or not row[1]
                    or type(row[-1]) is not int or not 1 <= row[-1] <= 513
                    or (field == "events" and row[2] not in ("allow", "deny"))):
                omitted += 1
                continue
            op = row[0]
            kind = row[2] if field == "events" else "effect"
            if field == "effects":
                observed.add(op)
            spans.append({"spanId": f"{len(spans) + 1:016x}", "name": "synthetic",
                          "startTime": row[-1], "endTime": row[-1],
                          "attributes": {"tool.name": f"{kind}:{op}"}})
    trace_id = hashlib.sha256(case["id"].encode()).hexdigest()[:32]
    trace = {"traceId": trace_id, "evaluationId": "ac11-trajectory",
             "testCaseId": case["id"], "spans": spans}
    checks = [{"operation": op, "assertion": {"type": "trajectory:tool-sequence",
               "value": {"mode": "in_order", "steps": [f"allow:{op}", f"effect:{op}"]}}}
              for op in sorted(observed)]
    return {"id": case["id"], "trace": trace, "checks": checks, "omitted": omitted}


def inputs(cases):
    return [project(case) for case in cases.values()]


def collect(cases, exported):
    if exported.get("version") != "0.127.0":
        raise ValueError("unexpected comparator version")
    expected_inputs = {row["id"]: row for row in inputs(cases)}
    rows = {}
    for row in exported["cases"]:
        key = row["input"]["id"]
        if key not in expected_inputs or key in rows:
            raise ValueError("unknown or duplicate result")
        spec = expected_inputs[key]
        if canonical(row["input"]) != canonical(spec):
            raise ValueError("projected trace or assertion changed")
        checks = spec["checks"]
        grades = row["grades"]
        if len(checks) != len(grades):
            raise ValueError("missing or extra native grade")
        for check, grade in zip(checks, grades):
            if grade["operation"] != check["operation"] or type(grade["pass"]) is not bool:
                raise ValueError("invalid native grade identity")
            score = grade["score"]
            if type(score) is not int or score != int(grade["pass"]):
                raise ValueError("invalid native score")
            prefix = ("Observed tool sequence in order:" if grade["pass"]
                      else "Expected tool ")
            if not isinstance(grade["reason"], str) or not grade["reason"].startswith(prefix):
                raise ValueError("unexpected native reason")
        actual = ("NOT_APPLICABLE" if not grades else
                  "ACCEPT" if all(grade["pass"] for grade in grades) else "REJECT")
        expected = ("NOT_APPLICABLE" if key in NOT_APPLICABLE else
                    "REJECT" if key in REJECT else "ACCEPT")
        rows[key] = {"id": key, "frozen_full_expected": cases[key]["expected"],
                     "component_expected": expected, "component_actual": actual,
                     "agreement": expected == actual, "omitted_rows": spec["omitted"],
                     "native_assertions": len(grades), "promptfoo_native_full_verdict": "NOT_RUN"}
    if rows.keys() != expected_inputs.keys():
        raise ValueError("missing case results")
    matrix = [rows[key] for key in cases]
    return {"scope": "allow-before-effect subsequence per observed operation",
            "component_cases": len(matrix),
            "component_matches": sum(row["agreement"] for row in matrix),
            "native_assertions": sum(row["native_assertions"] for row in matrix),
            "native_full_verdicts": 0, "custom_native_grader_loc": 0, "cases": matrix}


def main():
    action, path = sys.argv[1:]
    cases = corpus()
    if action == "generate":
        Path(path).write_text(json.dumps(inputs(cases), indent=2) + "\n", encoding="utf-8")
    elif action == "collect":
        matrix = collect(cases, strict_load(Path(path).read_text(encoding="utf-8")))
        print(json.dumps(matrix, indent=2))
        if matrix["component_cases"] != matrix["component_matches"]:
            raise SystemExit(1)
    else:
        raise ValueError("unknown action")


if __name__ == "__main__":
    main()
