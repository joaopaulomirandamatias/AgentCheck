import json
from pathlib import Path
here=Path(__file__).resolve().parent
data=json.loads((here.parents[1]/"replay/fixtures/temporal-v1.json").read_text())
tests=[]
for c in data["cases"]:
    tests.append({"description":c["id"],"vars":{"payload":json.dumps({"case":{k:v for k,v in c.items() if k!="expected"},"fixture":data["fixture"]}),"expected":c["expected"]},"assert":[{"type":"javascript","value":"file://assert.js"}]})
(here/"generated.json").write_text(json.dumps({"providers":["echo"],"prompts":["{{payload}}"],"tests":tests},indent=2))
