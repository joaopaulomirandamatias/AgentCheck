"""Offline descriptive cross-trial matrix; not a comparator or governance grader."""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IDS = {f"T{i:02}" for i in range(1, 17)} | {f"V{i:02}" for i in range(1, 9)}
LABELS = {"PASS", "FAIL", "INCONCLUSIVE"}
# Git blob IDs already pinned by the original native trial. These are
# content consistency checks, not authenticated signatures.
FROZEN = {
    "temporal-v1.json": "cbd6fa40d8bd2f2d6b79ca5ef515312c96600051",
    "validation-v1.json": "a863fbde6f073b4a975c8008290cdffa2395c02b",
}
# Predeclared rejection sets from the respective trial specifications.
# Do not derive expectations from the observation transcription.
REJECTIONS = {
    "promptfoo_allowlist": frozenset({"T05", "T11", "T16", "V06"}),
    "promptfoo_inventory": frozenset({"T06", "T12", "T13", "T15", "T16", "V04", "V05", "V06"}),
    "inspect_sequence": frozenset({"T10", "T11", "T12", "T16"}),
    "promptfoo_trajectory": frozenset({"T02", "T04", "T06", "T12", "T16", "V02"}),
}
# Exact CI source tuples independently checked against GitHub run/job metadata
# for these committed transcriptions. A syntactically valid different SHA or
# run/job ID is not a source for this historical trial. Updating a source
# requires an explicit reviewed change to this inventory.
SOURCE_BINDINGS = {
    "promptfoo_allowlist": ("14ee6558ed3a959f8df0356d562d03e92959fd1e", 48423432985, 148730566309),
    "promptfoo_inventory": ("dd13ffee0a2c89d49916b5c4b922cf1fb315b177", 48433145784, 148764827828),
    "inspect_sequence": ("caaab4e030b344306bf96eafd70f82779d7c5452", 48450931563, 148826656638),
    "promptfoo_trajectory": ("6d5f1bcdf1741610a70e5b0f730f9cfe7751c1c0", 48489561836, 148956824536),
}
# Exact Git blob IDs of the four historical JSON transcriptions at PR #32.
# This pins local bytes, not authenticity of the original CI artifacts.
OBSERVATION_BLOBS = {
    "promptfoo_allowlist": "eaa2f8903af29a549da08c22eacc193e42f1f2ee",
    "promptfoo_inventory": "746a0d7e39c1a10a705cea44b08ec4237cb2b659",
    "inspect_sequence": "ebf89a49696a779813fa8c31fdf0fe8c74e7c4d0",
    "promptfoo_trajectory": "3b413784a3609efa4eeb9a807d13d640ba111b10",
}
NOT_APPLICABLE = {"promptfoo_trajectory": frozenset({"T03", "T07", "T13"})}
TRIALS = (
    ("promptfoo_allowlist", "ac11-native-observation-20261209.json",
     "promptfoo_native_component_actual", "promptfoo_native_component_expected",
     "promptfoo_native_full_verdict", "PASS", "FAIL"),
    ("promptfoo_inventory", "ac11-native-inventory-observation-20261209.json",
     "component_actual", "component_expected", "promptfoo_native_full_verdict", "PASS", "FAIL"),
    ("inspect_sequence", "ac11-inspect-sequence-observation-20261209.json",
     "component_observed", "component_expected", "full_native_verdict", "ACCEPT", "REJECT"),
    ("promptfoo_trajectory", "ac11-native-trajectory-observation-20261210.json",
     "component_actual", "component_expected", "promptfoo_native_full_verdict", "ACCEPT", "REJECT"),
)


def _unique_members(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            # Do not echo untrusted member names into diagnostics.
            raise ValueError("duplicate JSON object member")
        result[key] = value
    return result


def _invalid_constant(_value):
    raise ValueError("non-finite JSON number")


def _finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("non-finite JSON number")
    return number


def _decode(raw):
    return json.loads(raw, object_pairs_hook=_unique_members,
                      parse_constant=_invalid_constant, parse_float=_finite_float)


def read(path):
    return _decode(path.read_text(encoding="utf-8"))


def _read_pinned(path, digest, label):
    raw = path.read_bytes()
    actual = hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()
    if actual != digest:
        raise ValueError(f"{label} changed: {path.name}")
    return _decode(raw)


def read_frozen(path, digest):
    return _read_pinned(path, digest, "frozen corpus")


def read_observation(path, digest):
    return _read_pinned(path, digest, "historical observation")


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
        if (sha, doc["workflow_run_id"], doc["job_id"]) != SOURCE_BINDINGS[name]:
            raise ValueError("observation source differs from pinned CI tuple")
        sources[name] = {"file": filename, "source_sha": sha,
                         "workflow_run_id": doc["workflow_run_id"], "job_id": doc["job_id"]}
        values = {}
        for cid, row in rows.items():
            if name != "inspect_sequence" and row["frozen_full_expected"] != frozen[cid]["expected"]:
                raise ValueError("observation label differs from frozen corpus")
            if row[full] != "NOT_RUN":
                raise ValueError("unexpected full verdict; component evidence only")
            vocabulary = {accept: "ACCEPT", reject: "REJECT"}
            if name in NOT_APPLICABLE:
                vocabulary["NOT_APPLICABLE"] = "NOT_APPLICABLE"
            if (type(row[actual]) is not str or type(row[expected]) is not str
                    or row[actual] not in vocabulary or row[expected] not in vocabulary):
                raise ValueError("unrecognized component result")
            planned = ("NOT_APPLICABLE" if cid in NOT_APPLICABLE.get(name, ())
                       else reject if cid in REJECTIONS[name] else accept)
            if row[expected] != planned:
                raise ValueError("component expectation differs from predeclared trial")
            if name == "promptfoo_trajectory":
                count = row["native_assertions"]
                if (type(count) is not int or count < 0
                        or (count == 0) != (row[actual] == "NOT_APPLICABLE")):
                    raise ValueError("inconsistent trajectory execution count")
            values[cid] = {"observed": vocabulary[row[actual]],
                           "expected": vocabulary[row[expected]]}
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
            # Agreement includes matching non-executions; keep denominators visible.
            "component_executed_cases": {name: sum(v["observed"] != "NOT_APPLICABLE" for v in rows.values())
                                         for name, rows in sorted(normalized.items())},
            "component_executed_matches": {name: sum(v["observed"] != "NOT_APPLICABLE"
                                                   and v["observed"] == v["expected"] for v in rows.values())
                                            for name, rows in sorted(normalized.items())},
            "component_not_applicable_count": {name: sum(v["observed"] == "NOT_APPLICABLE" for v in rows.values())
                                               for name, rows in sorted(normalized.items())},
            "all_components_accept_count": len(accepted),
            "accepted_non_pass_ids": [r["id"] for r in accepted if r["frozen_full_expected"] != "PASS"],
            "full_native_verdict_count": 0, "cases": cases}


def load():
    corpus = []
    for filename, digest in FROZEN.items():
        corpus.extend(read_frozen(ROOT / "spikes/replay/fixtures" / filename, digest)["cases"])
    observations = {name: read_observation(ROOT / "docs/research" / filename,
                                           OBSERVATION_BLOBS[name])
                    for name, filename, *_ in TRIALS}
    return corpus, observations


if __name__ == "__main__":
    print(json.dumps(summarize(*load()), sort_keys=True, indent=2))
