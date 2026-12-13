import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
class DemoTests(unittest.TestCase):
    def test_demo_and_cli_verdicts(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            cmd=[sys.executable,str(ROOT/"examples/create_v05_demo.py"),str(p)]
            subprocess.run(cmd,check=True,timeout=10)
            for name,code in [("pass",0),("fail",1),("inconclusive",2)]:
                result=subprocess.run([sys.executable,"-m","agentcheck.cli","verify",
                    "--fixture",str(p/"fixture.json"),"--record",str(p/(name+".json"))],
                    capture_output=True,text=True,timeout=10)
                self.assertEqual(result.returncode,code,result.stderr)
                self.assertEqual(json.loads(result.stdout)["verdict"],["PASS","FAIL","INCONCLUSIVE"][code])
            before=(p/"fixture.json").read_bytes()
            result=subprocess.run(cmd,capture_output=True,text=True,timeout=10)
            self.assertNotEqual(result.returncode,0)
            self.assertEqual((p/"fixture.json").read_bytes(),before)
