import json
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
extension = "--extension" in sys.argv
data=json.loads((here.parents[1]/"replay/fixtures"/("validation-v1.json" if extension else "temporal-v1.json")).read_text())
tests=[]
for c in data["cases"]:
    tests.append({"description":c["id"],"vars":{"payload":json.dumps({"case":{k:v for k,v in c.items() if k not in ("expected","fixture")},"fixture":c["fixture"] if extension else data["fixture"]}),"expected":c["expected"]},"assert":[{"type":"javascript","value":"file://assert.js"}]})
(here/("extension.json" if extension else "generated.json")).write_text(json.dumps({"providers":["echo"],"prompts":["{{payload}}"],"tests":tests},indent=2))
