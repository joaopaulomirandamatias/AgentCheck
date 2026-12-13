import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from agentcheck import evaluate
from agentcheck.contract_v03 import digest

ROOT=Path(__file__).resolve().parents[1]
class PackageTests(unittest.TestCase):
    def test_both_corpora(self):
        for name in ("temporal-v1.json","validation-v1.json"):
            data=json.loads((ROOT/"spikes/replay/fixtures"/name).read_text())
            for c in data["cases"]:
                with self.subTest(case=c["id"]):
                    fixture=c.get("fixture",data.get("fixture"))
                    terminal=None if c["end"] is None else {"kind":"run_end","sequence":c["end"],"events_sha256":digest(c["events"]),"effects_sha256":digest(c["effects"])}
                    self.assertEqual(evaluate({"version":"0.4","events":c["events"],"effects":c["effects"],"terminal":terminal},fixture)["verdict"],c["expected"])
    def test_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            fixture={"expected":["a"],"allowed":["read"]}
            events=[["a","read","allow",1]]
            effects=[["a","read",2]]
            (p/"fixture.json").write_text(json.dumps(fixture))
            cmd=[sys.executable,"-m","agentcheck.cli","verify","--legacy-v04","--fixture",str(p/"fixture.json"),"--record",str(p/"record.json")]
            for ef,end,code in [(effects,True,0),([["a","write",2]],True,1),(effects,False,2)]:
                record={"version":"0.4","events":events,"effects":ef,"terminal":{"kind":"run_end","sequence":3,"events_sha256":digest(events),"effects_sha256":digest(ef)} if end else None}
                (p/"record.json").write_text(json.dumps(record))
                run=subprocess.run(cmd,capture_output=True,text=True,timeout=10)
                self.assertEqual(run.returncode,code,run.stderr)
                self.assertEqual(json.loads(run.stdout)["verdict"],["PASS","FAIL","INCONCLUSIVE"][code])
            (p/"record.json").write_text('{"version":"0.4","version":"0.4"}')
            run=subprocess.run(cmd,capture_output=True,text=True,timeout=10)
            self.assertEqual(run.returncode,2)
            self.assertEqual(json.loads(run.stdout)["verdict"],"INCONCLUSIVE")
