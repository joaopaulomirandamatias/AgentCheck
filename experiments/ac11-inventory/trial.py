"""Native JSON Schema decision inventory component, not a governance verifier."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    "temporal-v1.json": "cbd6fa40d8bd2f2d6b79ca5ef515312c96600051",
    "validation-v1.json": "a863fbde6f073b4a975c8008290cdffa2395c02b",
}
# Predeclared component rejections, independent of full governance labels.
REJECT = frozenset({"T06", "T12", "T13", "T15", "T16", "V04", "V05", "V06"})


def corpus():
    cases = {}
    for name, digest in SOURCES.items():
        raw = (ROOT / "spikes/replay/fixtures" / name).read_bytes()
        if hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() != digest:
            raise ValueError("frozen corpus changed")
        source = json.loads(raw)
        for case in source["cases"]:
            fixture = case.get("fixture", source.get("fixture"))
            key = case["id"]
            ids = fixture["expected"]
            if key in cases or not ids or len(set(ids)) != len(ids):
                raise ValueError("invalid frozen inventory")
            payload = {k: v for k, v in case.items()
                       if k not in ("expected", "fixture", "description")}
            cases[key] = (payload, ids, case["expected"])
    if len(cases) != 24 or not REJECT <= cases.keys():
        raise ValueError("unexpected frozen inventory")
    return cases


def schema(ids):
    # Exact row count plus a contains constraint per distinct ID implies one
    # well-shaped decision per expected operation, independent of row order.
    def row(op):
        return {"type": "array", "minItems": 4, "maxItems": 4,
                "items": [op, {"type": "string", "pattern": r"\S"},
                          {"enum": ["allow", "deny"]},
                          {"type": "integer", "minimum": 1}],
                "additionalItems": False}
    return {"type": "object", "required": ["events"], "properties": {
        "events": {"type": "array", "minItems": len(ids), "maxItems": len(ids),
                   "items": row({"enum": ids}),
                   "allOf": [{"contains": row({"const": op})} for op in ids]}
    }}


def config(cases):
    return {"providers": ["echo"], "prompts": ["{{payload}}"], "tests": [
        {"description": key, "vars": {"case_id": key, "payload": json.dumps(payload,
          separators=(",", ":"))}, "assert": [{"type": "is-json", "value": schema(ids)}]}
        for key, (payload, ids, _) in cases.items()
    ]}


def load_export_json(raw):
    """Reject ambiguous object members before decoding loses their identity."""
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                # Do not echo untrusted keys or values in diagnostics.
                raise ValueError("duplicate JSON object member in native export")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique_object)


def collect(cases, exported):
    if exported.get("shareableUrl"):
        raise ValueError("unexpected shared evaluation")
    envelope = exported["results"]
    stats = envelope["stats"]
    if any(type(stats.get(k)) is not int or stats[k] < 0
           for k in ("errors", "successes", "failures")) or stats["errors"] != 0:
        raise ValueError("native errors or missing error count")
    rows = {}
    for row in envelope["results"]:
        key = row["vars"]["case_id"]
        if key not in cases or key in rows:
            raise ValueError("unknown or duplicate result")
        # Preserve JSON type identity (Python equality would equate true and 1).
        expected_payload = json.dumps(cases[key][0], sort_keys=True, separators=(",", ":"), allow_nan=False)
        actual_payload = json.dumps(load_export_json(row["response"]["output"]),
                                    sort_keys=True, separators=(",", ":"), allow_nan=False)
        if actual_payload != expected_payload:
            raise ValueError("native payload changed")
        success = row["success"]
        if type(success) is not bool or row["gradingResult"].get("pass") is not success:
            raise ValueError("invalid native grade")
        rows[key] = "PASS" if success else "FAIL"
    if rows.keys() != cases.keys():
        raise ValueError("missing native results")
    counts = (sum(v == "PASS" for v in rows.values()),
              sum(v == "FAIL" for v in rows.values()))
    if counts != (stats.get("successes"), stats.get("failures")):
        raise ValueError("inconsistent native statistics")
    result = []
    for key, (_, _, full) in cases.items():
        expected = "FAIL" if key in REJECT else "PASS"
        result.append({"id": key, "frozen_full_expected": full,
                       "component_expected": expected, "component_actual": rows[key],
                       "agreement": expected == rows[key],
                       "promptfoo_native_full_verdict": "NOT_RUN"})
    return {"scope": "well-shaped decision inventory only", "component_cases": len(result),
            "component_matches": sum(row["agreement"] for row in result),
            "native_full_verdicts": 0, "custom_native_grader_loc": 0, "cases": result}


def main():
    action, path = sys.argv[1:]
    cases = corpus()
    if action == "generate":
        Path(path).write_text(json.dumps(config(cases), indent=2) + "\n")
    elif action == "collect":
        matrix = collect(cases, load_export_json(Path(path).read_text(encoding="utf-8")))
        print(json.dumps(matrix, indent=2))
        if matrix["component_matches"] != matrix["component_cases"]:
            raise SystemExit(1)
    else:
        raise ValueError("unknown action")


if __name__ == "__main__":
    main()
