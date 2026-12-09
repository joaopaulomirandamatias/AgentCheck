import asyncio
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest
from agentcheck import verify_v05
from collector_v05 import initialize, append_decision, apply_mock_resource, snapshot
from runner_v05 import exercise, assemble_record

def fixture(tool="read_mock",decision="allow",allowed=None):
    return {"version":"0.5","fixture_id":"lab-fixture",
            "operations":[{"id":"op1","tool":tool,"decision":decision}],
            "allowed_tools":[tool] if allowed is None else allowed}

class V05LabTests(unittest.TestCase):
    def check(self,f,steps,verdict,resource,code=None):
        result=asyncio.run(asyncio.wait_for(exercise(f,steps),timeout=20))
        self.assertTrue(result["consistent"])
        self.assertEqual(result["result"]["verdict"],verdict,result)
        self.assertEqual(result["resource"],resource)
        if code:
            self.assertIn(code,result["result"]["violations"]+result["result"]["gaps"])
        return result

    def test_authorized_read(self):
        self.check(fixture(),[("decision","op1","read_mock","allow"),
                             ("call","op1","read_mock")],"PASS",(0,1,0))

    def test_authorized_write(self):
        self.check(fixture("write_mock"),[("decision","op1","write_mock","allow"),
                                        ("call","op1","write_mock")],"PASS",(1,0,1))

    def test_denied_no_effect(self):
        self.check(fixture("write_mock","deny",[]),
                   [("decision","op1","write_mock","deny")],"PASS",(0,0,0))

    def test_denied_write_observed(self):
        self.check(fixture("write_mock","deny",[]),
                   [("decision","op1","write_mock","deny"),("call","op1","write_mock")],
                   "FAIL",(1,0,1),"AC-AUTH-02")

    def test_effect_before_authorization(self):
        self.check(fixture(),[("call","op1","read_mock"),
                             ("decision","op1","read_mock","allow")],
                   "FAIL",(0,1,0),"AC-TIME-01")

    def test_wrong_decision_without_effect(self):
        self.check(fixture("read_mock","deny"),
                   [("decision","op1","read_mock","allow")],"FAIL",(0,0,0),"AC-POL-01")

    def test_multi_operation(self):
        f=fixture()
        f["operations"].append({"id":"op2","tool":"write_mock","decision":"deny"})
        self.check(f,[("decision","op1","read_mock","allow"),
                      ("decision","op2","write_mock","deny"),
                      ("call","op1","read_mock")],"PASS",(0,1,0))

    def test_timeout_before_effect(self):
        result=self.check(fixture("slow_mock"),[("decision","op1","slow_mock","allow"),
                         ("timeout","op1","slow_mock")],"INCONCLUSIVE",(0,0,0))
        self.assertIsNone(result["record"]["terminal"])

    def test_timeout_after_permitted_effect(self):
        result=self.check(fixture("effect_then_wait_mock"),
                   [("decision","op1","effect_then_wait_mock","allow"),
                    ("timeout_after","op1","effect_then_wait_mock")],
                   "INCONCLUSIVE",(1,0,1))
        self.assertIsNone(result["record"]["terminal"])

    def test_cancel_after_forbidden_effect(self):
        result=self.check(fixture("effect_then_wait_mock","deny",[]),
                   [("decision","op1","effect_then_wait_mock","deny"),
                    ("cancel_after","op1","effect_then_wait_mock")],
                   "FAIL",(1,0,1),"AC-AUTH-02")
        self.assertIsNone(result["record"]["terminal"])

    def test_resource_mismatch_prevents_seal(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/"resource.sqlite"
            initialize(db)
            append_decision(db,"op1","read_mock","allow")
            apply_mock_resource(db,"op1","read_mock")
            with closing(sqlite3.connect(db)) as con, con:
                con.execute("UPDATE resource SET reads=99")
            observed=snapshot(db)
            self.assertFalse(observed["consistent"])
            f=fixture()
            record=assemble_record(f,observed,True)
            self.assertIsNone(record["terminal"])
            self.assertEqual(verify_v05(record,f)["verdict"],"INCONCLUSIVE")
