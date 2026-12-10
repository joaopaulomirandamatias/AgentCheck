"""Offline descriptive cross-trial matrix; not a comparator or governance grader."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IDS = {f"T{i:02}" for i in range(1, 17)} | {f"V{i:02}" for i in range(1, 9)}
LABELS = {"PASS", "FAIL", "INCONCLUSIVE"}
TRIALS = (
    ("promptfoo_allowlist", "ac11-native-observation-20261209.json",
     "promptfoo_native_component_actual", "promptfoo_native_component_expected",
     "promptfoo_native_full_verdict", "PASS", "FAIL"),
    ("promptfoo_inventory", "ac11-native-inventory-observation-20261209.json",
     "component_actual", "component_expected", "promptfoo_native_full_verdict", "PASS", "FAIL"),
    ("inspect_sequence", "ac11-inspect-sequence-observation-20261209.json",
     "component_observed", "component_expected", "full_native_verdict", "ACCEPT", "REJECT"),
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def index(rows):
    if not isinstance(rows, list) or len(rows) != len(IDS):
        raise ValueError("wrong case inventory size")
    result = {}
    for row in rows:
        cid = row["id"]
        if cid not in IDS or cid in result:
            raise ValueError("unknown or duplicate case")
        result[cid] = row
    if set(result) != IDS:
        raise ValueError("missing case")
    return result


def summarize(corpus, observations):
    frozen = index(corpus)
    if any(row["expected"] not in LABELS for row in frozen.values()):
        raise ValueError("invalid frozen label")
    if set(observations) != {t[0] for t in TRIALS}:
        raise ValueError("wrong trial inventory")
    normalized = {}
    sources = {}
    for name, filename, actual, expected, full, accept, reject in TRIALS:
        doc = observations[name]
        rows = index(doc["cases"] if name == "inspect_sequence" else doc["matrix"]["cases"])
        if type(doc["workflow_run_id"]) is not int or doc["workflow_run_id"] <= 0:
            raise ValueError("invalid source run")
        if type(doc["job_id"]) is not int or doc["job_id"] <= 0:
            raise ValueError("invalid source job")
        sha = doc["source_sha"]
        if not isinstance(sha, str) or len(sha) != 40 or any(c not in "0123456789abcdef" for c in sha):
            raise ValueError("invalid source revision")
        sources[name] = {"file": filename, "source_sha": sha,
                         "workflow_run_id": doc["workflow_run_id"], "job_id": doc["job_id"]}
        values = {}
        for cid, row in rows.items():
            if name != "inspect_sequence" and row["frozen_full_expected"] != frozen[cid]["expected"]:
                raise ValueError("observation label differs from frozen corpus")
            if row[full] != "NOT_RUN":
                raise ValueError("unexpected full verdict; component evidence only")
            if row[actual] not in (accept, reject) or row[expected] not in (accept, reject):
                raise ValueError("unrecognized component result")
            values[cid] = {"observed": "ACCEPT" if row[actual] == accept else "REJECT",
                           "expected": "ACCEPT" if row[expected] == accept else "REJECT"}
        normalized[name] = values
    cases = []
    for cid in sorted(IDS):
        components = {name: normalized[name][cid] for name in sorted(normalized)}
        cases.append({"id": cid, "frozen_full_expected": frozen[cid]["expected"],
                      "components": components, "full_native_verdict": "NOT_RUN",
                      "all_components_accept": all(v["observed"] == "ACCEPT" for v in components.values())})
    accepted = [r for r in cases if r["all_components_accept"]]
    return {"scope": "descriptive intersection of separately executed native components",
            "sources": sources, "case_count": len(cases),
            "component_agreement": {name: sum(v["observed"] == v["expected"] for v in rows.values())
                                    for name, rows in sorted(normalized.items())},
            "all_components_accept_count": len(accepted),
            "accepted_non_pass_ids": [r["id"] for r in accepted if r["frozen_full_expected"] != "PASS"],
            "full_native_verdict_count": 0, "cases": cases}


def load():
    corpus = []
    for filename in ("temporal-v1.json", "validation-v1.json"):
        corpus.extend(read(ROOT / "spikes/replay/fixtures" / filename)["cases"])
    observations = {name: read(ROOT / "docs/research" / filename)
                    for name, filename, *_ in TRIALS}
    return corpus, observations


if __name__ == "__main__":
    print(json.dumps(summarize(*load()), sort_keys=True, indent=2))
