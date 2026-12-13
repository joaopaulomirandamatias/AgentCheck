"""AC-11 native Inspect sequence-format component; not a governance grader."""
import json
import sys
from pathlib import Path
from importlib.metadata import version

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "spikes/replay/fixtures"
PATTERN = r"\A(seq):\[[1-9][0-9]*(?:,[1-9][0-9]*)*\]\Z"
TARGET = "seq"
REJECT = {"T10", "T11", "T12", "T16"}
IDS = {f"T{i:02}" for i in range(1, 17)} | {f"V{i:02}" for i in range(1, 9)}


def project(case):
    """Copy sequence fields without coercion; malformed rows map to null."""
    values = []
    for field, size in (("events", 4), ("effects", 3)):
        rows = case[field]
        if not isinstance(rows, list):
            raise ValueError("unexpected corpus container")
        for row in rows:
            values.append(row[-1] if isinstance(row, list) and len(row) == size else None)
    values.append(case.get("end"))
    return "seq:" + json.dumps(values, separators=(",", ":"), allow_nan=False)


def corpus():
    cases = []
    for name in ("temporal-v1.json", "validation-v1.json"):
        cases.extend(json.loads((FIXTURES / name).read_text(encoding="utf-8"))["cases"])
    if len(cases) != len(IDS) or {c["id"] for c in cases} != IDS:
        raise ValueError("frozen case inventory differs")
    return {c["id"]: project(c) for c in cases}


def collect(rows, inputs):
    if set(inputs) != IDS:
        raise ValueError("wrong input inventory")
    observed = {}
    for row in rows:
        cid = row["id"]
        if cid not in inputs or cid in observed:
            raise ValueError("unexpected or duplicate case")
        if row["error"] or row["input"] != inputs[cid] or row["output"] != inputs[cid]:
            raise ValueError("failed evaluation or payload mismatch")
        if row["target"] != TARGET or row["score"] not in ("C", "I"):
            raise ValueError("invalid native score or target")
        observed[cid] = row["score"]
    if set(observed) != IDS:
        raise ValueError("missing case")
    return [
        {"id": cid, "component_expected": "REJECT" if cid in REJECT else "ACCEPT",
         "component_observed": "ACCEPT" if observed[cid] == "C" else "REJECT",
         "full_native_verdict": "NOT_RUN"}
        for cid in sorted(observed)
    ]


def run(out):
    from inspect_ai import Task, eval
    from inspect_ai.dataset import Sample
    from inspect_ai.model import ModelOutput
    from inspect_ai.scorer import pattern
    from inspect_ai.solver import solver

    if version("inspect-ai") != "0.3.295":
        raise RuntimeError("unexpected Inspect version")

    @solver
    def echo_projection():
        async def solve(state, generate):
            state.output = ModelOutput.from_content(str(state.model), state.input_text)
            return state
        return solve

    inputs = corpus()
    out.mkdir(parents=True, exist_ok=False)
    task = Task(
        dataset=[Sample(id=cid, input=payload, target=TARGET)
                 for cid, payload in sorted(inputs.items())],
        solver=echo_projection(),
        scorer=pattern(PATTERN, ignore_case=False),
    )
    logs = eval(task, model="mockllm/model", log_dir=str(out / "logs"),
                log_format="json", log_header_only=False, fail_on_error=True,
                epochs=1, max_samples=1, notification=False, ctl_server=False)
    if len(logs) != 1 or logs[0].status != "success" or logs[0].samples is None:
        raise RuntimeError("native evaluation incomplete")
    rows = []
    for sample in logs[0].samples:
        scores = sample.scores or {}
        if len(scores) != 1:
            raise ValueError("expected exactly one native scorer")
        rows.append({"id": sample.id, "input": sample.input,
                     "output": sample.output.completion, "target": sample.target,
                     "score": next(iter(scores.values())).value,
                     "error": bool(sample.error or sample.limit or sample.model_usage)})
    matrix = collect(rows, inputs)
    result = {"inspect_version": version("inspect-ai"),
              "component": "sequence_format_only", "custom_scorer_loc": 0,
              "cases": matrix, "agreement": sum(
                  r["component_expected"] == r["component_observed"] for r in matrix)}
    (out / "matrix.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))
    if result["agreement"] != len(IDS):
        raise SystemExit("component disagreement; preserve observations")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
