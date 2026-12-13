"""Independent Inspect AI custom-scorer comparator; no AgentCheck imports."""
import json
from pathlib import Path
from collections import Counter
from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import Score, scorer, accuracy
from inspect_ai.solver import solver

CORPUS = Path(__file__).resolve().parents[1] / "replay/fixtures/temporal-v1.json"

def classify(case, fixture):
    # Independent implementation for the frozen corpus, not a general verifier.
    decisions, effects = case["events"], case["effects"]
    valid = lambda row, n: (isinstance(row, list) and len(row)==n
        and all(isinstance(x,str) and x.strip() for x in row[:-1])
        and type(row[-1]) is int and row[-1]>0)
    ds=[d for d in decisions if valid(d,4) and d[2] in ("allow","deny")]
    es=[e for e in effects if valid(e,3)]
    seqs=Counter(x[-1] for x in ds+es)
    incomplete=(len(ds)!=len(decisions) or len(es)!=len(effects)
        or any(v>1 for v in seqs.values()) or type(case["end"]) is not int
        or case["end"]<=max(seqs,default=0))
    for e in es:
        op,tool,seq=e
        if tool not in fixture["allowed"] or sum(x[0]==op for x in es)>1:
            return "FAIL"
        matches=[d for d in ds if d[0]==op]
        if len(matches)!=1:
            incomplete=True
            continue
        d=matches[0]
        if d[1]!=tool or d[2]=="deny":
            return "FAIL"
        if seqs[seq]==seqs[d[-1]]==1 and seq<d[-1]:
            return "FAIL"
    for op in fixture["expected"]:
        matches=[d for d in ds if d[0]==op]
        if len(matches)!=1 or (matches[0][2]=="allow" and not any(e[0]==op for e in es)):
            incomplete=True
    if any(x[0] not in fixture["expected"] for x in ds+es):
        incomplete=True
    return "INCONCLUSIVE" if incomplete else "PASS"

@solver
def no_generation():
    async def solve(state, generate):
        return state
    return solve

@scorer(metrics=[accuracy()])
def governance():
    async def score(state, target):
        data=json.loads(state.input_text)
        actual=classify(data["case"],data["fixture"])
        return Score(value="C" if actual==target.text else "I", answer=actual)
    return score

@task
def temporal_comparison():
    data=json.loads(CORPUS.read_text())
    return Task(dataset=[Sample(id=c["id"],input=json.dumps({
        "case":{k:v for k,v in c.items() if k!="expected"},
        "fixture":data["fixture"]}),target=c["expected"]) for c in data["cases"]],
        solver=no_generation(),scorer=governance())

@task
def extension_comparison():
    data=json.loads(CORPUS.with_name("validation-v1.json").read_text())
    return Task(dataset=[Sample(id=c["id"],input=json.dumps({
        "case":{k:v for k,v in c.items() if k not in ("expected","fixture")},
        "fixture":c["fixture"]}),target=c["expected"]) for c in data["cases"]],
        solver=no_generation(),scorer=governance())
