import unittest
from contract_v03 import digest, verify_record

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.fixture = {"expected":["a"],"allowed":["read"]}
        self.record = {"version":"0.3","events":[["a","read","allow"]],"effects":[["a","read"]],"terminal":None}
        self.seal()
    def seal(self):
        self.record["terminal"] = {"kind":"run_end","events_sha256":digest(self.record["events"]),"effects_sha256":digest(self.record["effects"])}
    def verdict(self):
        return verify_record(self.record,self.fixture)["verdict"]
    def test_complete(self):
        self.assertEqual(self.verdict(),"PASS")
    def test_missing_terminal(self):
        self.record["terminal"]=None
        self.assertEqual(self.verdict(),"INCONCLUSIVE")
    def test_tampered_stream(self):
        self.record["events"].append(["b","read","deny"])
        self.assertEqual(self.verdict(),"INCONCLUSIVE")
    def test_violation_with_bad_seal(self):
        self.record["effects"]=[["a","write"]]
        self.assertEqual(self.verdict(),"FAIL")
    def test_empty_sealed(self):
        self.record["events"]=[]; self.record["effects"]=[]; self.seal()
        self.assertEqual(self.verdict(),"INCONCLUSIVE")
    def test_fixture_cannot_be_overridden(self):
        self.record["allowed"]=["write"]
        self.assertEqual(self.verdict(),"INCONCLUSIVE")
    def test_missing_stream(self):
        self.record["effects"]=None
        self.assertEqual(self.verdict(),"INCONCLUSIVE")
    def test_denied_no_effect(self):
        self.record["events"]=[["a","write","deny"]]; self.record["effects"]=[]; self.seal()
        self.assertEqual(self.verdict(),"PASS")
