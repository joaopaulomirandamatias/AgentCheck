"""Export case-level results for the frozen synthetic corpus."""
import json
import sys
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"replay"))
from test_temporal import DATA, record
from temporal import evaluate

extension = json.loads((Path(__file__).resolve().parents[1]/"replay/fixtures/validation-v1.json").read_text())
rows=[]
for case in DATA["cases"]+extension["cases"]:
    start=time.perf_counter_ns()
    result=evaluate(record(case),case.get("fixture",DATA["fixture"]))
    rows.append({"id":case["id"],"expected":case["expected"],"actual":result["verdict"],
                 "elapsed_ns":time.perf_counter_ns()-start,"diagnostics":result})
print(json.dumps({"cases":rows,"matches":sum(x["actual"]==x["expected"] for x in rows)},indent=2))
if any(x["actual"]!=x["expected"] for x in rows):
    sys.exit(1)
