"""Offline index of nine separate historical component trials, not a verdict.

The reviewed Git blob IDs pin exact transcriptions, not artifact authenticity.
No comparator or target execution, no network, and no pooled accuracy score.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# trial, blob, source revision, workflow, job, artifact, result key, row key
SOURCES = (
    ("agt-content-hash", "e040d9a96febeae2716b7685d1b5e5f58d254719", "dcb3e517cdcdb1b71fd9214e8823e1c84248b53e", 48517540776, 149051426799, 16390981406, "result", "cases"),
    ("agt-dispatcher", "84eeced912e66c9e97383d7d185af1ffccadf6c4", "f5cc4e432d98817938da32eae6786cb26950c4d9", 48559390862, 149197293984, 16413260463, "result", "cases"),
    ("agt-receipt-chain", "708a952a5c55fd3ed6929ea9f93acef92db2d63f", "f0f9eb718462afdbfcc5c40cc146d378635bad0e", 48585065343, 149289150931, 16422583565, "observation", "rows"),
    ("agt-receipt-cli", "da28591180b55146df40d65d891eb5ca18013acd", "fd40947534bc4b356ec6b8cad793858790de696b", 48596613199, 149330909253, 16429428072, "observation", "rows"),
    ("independent-effect-inventory", "f413862f2e6c2d506f7ab004d41b47f4bbff6677", "8fb3e94c8a302a1f687b3e0939d48992188afad7", 48607963501, 149372077473, 16434411443, None, "rows"),
    ("mock-effect-collector", "f9f768f6bd6a64005bdcf76d13ec1c2afd60ecad", "cbcebf38c0e7c16773b13d98b77fd0771fdb2757", 48620802692, 149418214335, 16442530260, None, "rows"),
    ("receipt-resource-correlation", "ba9a549dbb75bddf14121d8896898668346ce8df", "862ad0447abae77b26585bc80cd627dac9c8ca23", 48631955583, 149457953064, 16450260007, "matrix", "rows"),
    ("mcp-receipt-correlation", "078a5c9f6a45ae9bc4381225266fb8a994bcc172", "08223d1def0697c28a86002098b6e4e576890680", 48643323165, 149498545640, 16453224624, "matrix", "rows"),
    ("native-callback-effects", "1a1059ae2facb72d78eb888fdaef4ce289ce89e5", "ee0b3291db9df16c63358109091886c83f32d05b", 48654080986, 149537007258, 16459851464, "matrix", "rows"),
)
MAX_BYTES = 1024 * 1024


def observation_path(root, trial):
    return root / "docs" / "research" / f"ac11-{trial}-observation-20261210.json"


def git_blob_id(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()


def row_match(trial, row):
    if trial == "agt-receipt-cli":
        return (row["expected_cli_exit"] == row["observed_cli_exit"]
                and row["expected_library"] == row["observed_library"])
    expected = row["expected"]
    if trial == "agt-dispatcher":
        if expected is None:
            return None
        observed = row["observed"]
        return (observed["status"] == "native_policy_decision"
                and all(observed[k] == v for k, v in expected.items()))
    return expected == row["observed"]


def build_index(root=ROOT):
    trials = []
    for trial, blob, sha, run, job, artifact, result_key, row_key in SOURCES:
        path = observation_path(root, trial)
        with path.open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES or git_blob_id(raw) != blob:
            raise ValueError(f"{trial}: transcription differs from pinned blob")
        doc = json.loads(raw)
        data = doc[result_key] if result_key else doc
        rows = data[row_key]
        ids = [row["id"] for row in rows]
        if len(ids) != len(set(ids)):
            raise ValueError(f"{trial}: duplicate case ID")
        scores = [row_match(trial, row) for row in rows]
        matches = scores.count(True)
        exploratory = scores.count(None)
        if matches != data["matches"]:
            raise ValueError(f"{trial}: inconsistent recorded match count")
        if "total" in data and data["total"] != len(rows):
            raise ValueError(f"{trial}: inconsistent row count")
        if "scored" in data and data["scored"] != len(rows) - exploratory:
            raise ValueError(f"{trial}: inconsistent scored count")
        trials.append({
            "trial": trial, "transcription_blob": blob, "source_commit": sha,
            "run_id": run, "job_id": job, "artifact_id": artifact,
            "rows": len(rows), "scored": len(rows) - exploratory,
            "matches": matches, "exploratory": exploratory,
            "disagreements": [i for i, score in zip(ids, scores) if score is False],
        })
    return {"scope": "separate_historical_component_trials",
            "artifact_authenticity": "NOT_VERIFIED",
            "independent_review": "NOT_ESTABLISHED",
            "full_governance_verdict": "NOT_RUN", "trials": trials}


def main():
    print(json.dumps(build_index(), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
