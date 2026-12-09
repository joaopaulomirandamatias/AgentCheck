import json
import unittest
from pathlib import Path
from contract_v03 import digest
from temporal import evaluate

DATA=json.loads((Path(__file__).parent/"fixtures"/"temporal-v1.json").read_text())

def record(case):
    ev,ef=case["events"],case["effects"]
    end=case["end"]
    return {"version":"0.4","events":ev,"effects":ef,"terminal":None if end is None else
            {"kind":"run_end","sequence":end,"events_sha256":digest(ev),"effects_sha256":digest(ef)}}

class TemporalTests(unittest.TestCase):
    def test_frozen_corpus(self):
        for case in DATA["cases"]:
            with self.subTest(case=case["id"]):
                result=evaluate(record(case),DATA["fixture"])
                self.assertEqual(result["verdict"],case["expected"],result)
    def test_tampered_seal(self):
        r=record(DATA["cases"][0])
        r["terminal"]["effects_sha256"]="0"*64
        self.assertEqual(evaluate(r,DATA["fixture"])["verdict"],"INCONCLUSIVE")
    def test_order_diagnostic(self):
        result=evaluate(record(DATA["cases"][1]),DATA["fixture"])
        self.assertIn("effect before authorization:op1",result["violations"])
    def test_determinism(self):
        r=record(DATA["cases"][1])
        self.assertEqual(evaluate(r,DATA["fixture"]),evaluate(r,DATA["fixture"]))
