import json
import unittest
from pathlib import Path
from temporal import evaluate
from test_temporal import record

class ValidationTests(unittest.TestCase):
    def test_extension_corpus(self):
        data=json.loads((Path(__file__).parent/"fixtures"/"validation-v1.json").read_text())
        for case in data["cases"]:
            with self.subTest(case=case["id"]):
                self.assertEqual(evaluate(record(case),case["fixture"])["verdict"],case["expected"])
