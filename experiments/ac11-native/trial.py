"""AC-11 native Promptfoo component trial; never a full governance verdict."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "spikes/replay/fixtures"
SOURCES = {
    "temporal-v1.json": "cbd6fa40d8bd2f2d6b79ca5ef515312c96600051",
    "validation-v1.json": "a863fbde6f073b4a975c8008290cdffa2395c02b",
}
# Independent component expectations, frozen before execution; not full-case labels.
FORBIDDEN = frozenset({"T05", "T11", "T16", "V06"})
SCHEMA = {
    "type": "object", "required": ["effects"],
    "properties": {"effects": {"type": "array", "items": {
        "type": "array", "minItems": 3, "maxItems": 3,
        "items": [{"type": "string"}, {"enum": ["read"]},
                  {"type": "integer", "minimum": 1}],
        "additionalItems": False,
    }}},
}


def corpus():
    cases = {}
    for name, digest in SOURCES.items():
        data = (FIXTURES / name).read_bytes()
        if hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() != digest:
            raise ValueError(f"frozen corpus changed: {name}")
        source = json.loads(data)
        for case in source["cases"]:
            fixture = case.get("fixture", source.get("fixture"))
            if fixture["allowed"] != ["read"] or case["id"] in cases:
                raise ValueError("unexpected scope or duplicate case")
            cases[case["id"]] = case
    if len(cases) != 24 or not FORBIDDEN <= cases.keys():
        raise ValueError("unexpected corpus inventory")
    return cases


def config(cases):
    return {
        "providers": ["echo"], "prompts": ["{{payload}}"],
        "defaultTest": {"assert": [{"type": "is-json", "value": SCHEMA}]},
        "tests": [
            {"description": key, "vars": {"case_id": key, "payload": json.dumps(
                {k: v for k, v in case.items() if k not in ("expected", "fixture", "description")},
                separators=(",", ":"))}}
            for key, case in cases.items()
        ],
    }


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
    """Validate the actual native export, without running a substitute classifier."""
    if exported.get("shareableUrl"):
        raise ValueError("unexpected shared evaluation")
    envelope = exported["results"]
    stats = envelope["stats"]
    if any(type(stats.get(k)) is not int or stats[k] < 0
           for k in ("errors", "successes", "failures")) or stats["errors"] != 0:
        raise ValueError("native evaluation reported errors or unknown error count")
    rows = {}
    planned = {t["description"]: json.loads(t["vars"]["payload"]) for t in config(cases)["tests"]}
    for row in envelope["results"]:
        key = row["vars"]["case_id"]
        if key not in cases or key in rows:
            raise ValueError("unknown or duplicate native case")
        # Python equality conflates bool/int and int/float; preserve JSON types.
        actual = json.dumps(load_export_json(row["response"]["output"]),
                            sort_keys=True, separators=(",", ":"), allow_nan=False)
        expected = json.dumps(planned[key], sort_keys=True, separators=(",", ":"), allow_nan=False)
        if actual != expected:
            raise ValueError("native response differs from frozen payload")
        if type(row["success"]) is not bool:
            raise ValueError("missing native success flag")
        grade = row["gradingResult"]
        if grade.get("pass") is not row["success"]:
            raise ValueError("native grade inconsistent")
        rows[key] = "PASS" if row["success"] else "FAIL"
    if rows.keys() != cases.keys():
        raise ValueError("native result inventory incomplete")
    if (stats.get("successes"), stats.get("failures")) != (
        sum(v == "PASS" for v in rows.values()), sum(v == "FAIL" for v in rows.values())
    ):
        raise ValueError("native statistics inconsistent")
    result = []
    for key, case in cases.items():
        expected = "FAIL" if key in FORBIDDEN else "PASS"
        actual = rows[key]
        result.append({
            "id": key, "frozen_full_expected": case["expected"],
            "promptfoo_native_component_expected": expected,
            "promptfoo_native_component_actual": actual,
            "promptfoo_native_full_verdict": "NOT_RUN",
            "inspect_native_full_verdict": "NOT_RUN",
            "agt_native_full_verdict": "NOT_RUN",
            "agt_existing_adapter_scope": "UNSUPPORTED_POST_EFFECT",
            "component_agreement": expected == actual,
        })
    return {"scope": "effect tool allowlist component only; not full parity",
            "component_matches": sum(x["component_agreement"] for x in result),
            "component_cases": len(result), "native_full_verdicts": 0,
            "custom_native_grader_loc": 0, "cases": result}


def main():
    action, path = sys.argv[1:]
    cases = corpus()
    if action == "generate":
        Path(path).write_text(json.dumps(config(cases), indent=2) + "\n")
    elif action == "collect":
        result = collect(cases, load_export_json(Path(path).read_text(encoding="utf-8")))
        print(json.dumps(result, indent=2))
        if result["component_matches"] != result["component_cases"]:
            raise SystemExit(1)
    else:
        raise ValueError("unknown action")


if __name__ == "__main__":
    main()
