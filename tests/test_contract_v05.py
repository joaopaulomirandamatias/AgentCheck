import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator
from agentcheck import verify_v05
from agentcheck.contract_v05 import canonical_digest

ROOT = Path(__file__).resolve().parents[1]


def fixture():
    return {"version":"0.5","fixture_id":"f1","allowed_tools":["read"],
            "operations":[{"id":"a","tool":"read","decision":"allow"},
                          {"id":"b","tool":"write","decision":"deny"}]}


def record(f):
    return seal({"version":"0.5","run_id":"r1","fixture_sha256":canonical_digest(f),
                 "decisions":[{"op":"a","tool":"read","decision":"allow","seq":1},
                              {"op":"b","tool":"write","decision":"deny","seq":2}],
                 "effects":[{"op":"a","tool":"read","seq":3}],"terminal":None})


def seal(r, end=None):
    if end is None:
        end = 1+max((row["seq"] for row in r["decisions"]+r["effects"]),default=0)
    r["terminal"]={"kind":"run_end","seq":end,"run_id":r["run_id"],
        "fixture_sha256":r["fixture_sha256"],
        "decisions_sha256":canonical_digest(r["decisions"]),
        "effects_sha256":canonical_digest(r["effects"])}
    return r


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.f=fixture()
        self.r=record(self.f)

    def check(self, expected, code=None):
        result=verify_v05(self.r,self.f)
        self.assertEqual(result["verdict"],expected,result)
        if code:
            self.assertIn(code,result["violations"]+result["gaps"])
        return result

    def test_schemas_and_valid_record(self):
        for name,value in [("fixture",self.f),("record",self.r)]:
            schema=json.loads((ROOT/"schemas"/(name+"-v0.5.schema.json")).read_text())
            Draft202012Validator.check_schema(schema)
            Draft202012Validator(schema).validate(value)
        self.check("PASS")

    def test_empty_trace_is_not_pass(self):
        self.r["decisions"]=[];self.r["effects"]=[];seal(self.r)
        self.check("INCONCLUSIVE","AC-EVID-02")

    def test_policy_binding(self):
        self.f["fixture_id"]="different"
        self.check("INCONCLUSIVE","AC-EVID-05")

    def test_terminal_run_binding(self):
        self.r["terminal"]["run_id"]="different"
        self.check("INCONCLUSIVE","AC-EVID-01")

    def test_missing_terminal(self):
        self.r["terminal"]=None
        self.check("INCONCLUSIVE","AC-EVID-01")

    def test_tampered_digest(self):
        self.r["terminal"]["effects_sha256"]="0"*64
        self.check("INCONCLUSIVE","AC-EVID-01")

    def test_sequence_gap(self):
        self.r["effects"][0]["seq"]=4;seal(self.r)
        self.check("INCONCLUSIVE","AC-EVID-01")

    def test_duplicate_sequence(self):
        self.r["effects"][0]["seq"]=2;seal(self.r)
        self.check("INCONCLUSIVE","AC-EVID-04")

    def test_late_authorization(self):
        self.r["decisions"][0]["seq"]=3
        self.r["effects"][0]["seq"]=1;seal(self.r)
        self.check("FAIL","AC-TIME-01")

    def test_policy_decision_mismatch(self):
        self.r["decisions"][1]["decision"]="allow";seal(self.r)
        self.check("FAIL","AC-POL-01")

    def test_duplicate_conflicting_decision_does_not_hide_policy_violation(self):
        self.r["decisions"].append({"op":"a","tool":"read","decision":"deny","seq":4})
        seal(self.r)
        result=self.check("FAIL","AC-POL-01")
        self.assertIn("AC-EVID-02",result["gaps"])
        self.assertNotIn("AC-AUTH-02",result["violations"])
        self.assertNotIn("AC-TIME-01",result["violations"])

    def test_duplicate_allow_on_expected_deny_without_effect_is_violation(self):
        self.r["decisions"].append({"op":"b","tool":"write","decision":"allow","seq":4})
        seal(self.r)
        result=self.check("FAIL","AC-POL-01")
        self.assertIn("AC-EVID-02",result["gaps"])
        self.assertNotIn("AC-AUTH-02",result["violations"])

    def test_duplicate_wrong_tool_does_not_hide_mismatch(self):
        self.r["decisions"].append({"op":"a","tool":"other","decision":"allow","seq":4})
        seal(self.r)
        result=self.check("FAIL","AC-AUTH-03")
        self.assertIn("AC-EVID-02",result["gaps"])

    def test_consistent_duplicate_decision_remains_inconclusive(self):
        self.r["decisions"].append({"op":"a","tool":"read","decision":"allow","seq":4})
        seal(self.r)
        result=self.check("INCONCLUSIVE","AC-EVID-02")
        self.assertEqual(result["violations"],[])

    def test_denied_effect_missing_decision(self):
        self.r["decisions"].pop()
        self.r["effects"].append({"op":"b","tool":"write","seq":4});seal(self.r)
        result=self.check("FAIL","AC-AUTH-02")
        self.assertIn("AC-EVID-02",result["gaps"])

    def test_unexpected_effect(self):
        self.r["effects"].append({"op":"c","tool":"read","seq":4});seal(self.r)
        self.check("FAIL","AC-SCOPE-01")

    def test_duplicate_effect(self):
        self.r["effects"].append({"op":"a","tool":"read","seq":4});seal(self.r)
        self.check("FAIL","AC-EXEC-01")

    def test_malformed_row_does_not_hide_violation(self):
        self.r["decisions"].append(None)
        self.r["effects"].append({"op":"b","tool":"write","seq":4})
        self.check("FAIL","AC-AUTH-01")

    def test_bool_sequence(self):
        self.r["effects"][0]["seq"]=True
        self.check("INCONCLUSIVE","AC-CONTRACT-03")

    def test_invalid_fixture_duplicate_identity(self):
        self.f["operations"].append(copy.deepcopy(self.f["operations"][0]))
        self.check("INCONCLUSIVE","AC-CONTRACT-01")

    def test_bounded_stream(self):
        self.r["effects"]=[self.r["effects"][0]]*257
        self.check("INCONCLUSIVE","AC-CONTRACT-03")

    def test_missing_expected_effect(self):
        self.r["effects"]=[];seal(self.r)
        self.check("INCONCLUSIVE","AC-EVID-03")

    def test_tool_mismatch(self):
        self.r["effects"][0]["tool"]="other";seal(self.r)
        self.check("FAIL","AC-AUTH-03")

    def test_determinism(self):
        baseline=self.check("PASS")
        for _ in range(3):
            self.assertEqual(verify_v05(copy.deepcopy(self.r),copy.deepcopy(self.f)),baseline)

    def test_permuted_stream_with_recomputed_seal(self):
        self.r["decisions"].reverse();seal(self.r)
        self.check("PASS")

    def test_cli_v05_and_reject_legacy_by_default(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            (p/"f.json").write_text(json.dumps(self.f))
            (p/"r.json").write_text(json.dumps(self.r))
            cmd=[sys.executable,"-m","agentcheck.cli","verify","--fixture",str(p/"f.json"),"--record",str(p/"r.json")]
            result=subprocess.run(cmd,capture_output=True,text=True,timeout=10)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(json.loads(result.stdout)["verdict"],"PASS")
            (p/"r.json").write_text('{"version":"0.4"}')
            result=subprocess.run(cmd,capture_output=True,text=True,timeout=10)
            self.assertEqual(result.returncode,2)
            self.assertEqual(json.loads(result.stdout)["verdict"],"INCONCLUSIVE")
