import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from jsonschema import Draft202012Validator
from agentcheck.reporting import create_report, invalid_input_report, render_html
from agentcheck.contract_v05 import canonical_digest
from test_contract_v05 import fixture, record, seal

ROOT=Path(__file__).resolve().parents[1]

class ReportTests(unittest.TestCase):
    def setUp(self):
        self.f=fixture()
        self.r=record(self.f)

    def check(self, report, verdict):
        self.assertEqual(report["verdict"],verdict)
        schema=json.loads((ROOT/"schemas/report-v0.1.schema.json").read_text())
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(report)
        self.assertEqual(sum(report["coverage"].values()),16)
        self.assertEqual(len({x["id"] for x in report["controls"]}),16)
        for status,n in report["coverage"].items():
            self.assertEqual(n,sum(x["status"]==status for x in report["controls"]))
        self.assertEqual(report["controls"],sorted(report["controls"],key=lambda c:c["id"]))
        return {c["id"]:c["status"] for c in report["controls"]}

    def test_complete_mixed_policy(self):
        p=create_report(self.r,self.f)
        self.assertEqual(set(self.check(p,"PASS").values()),{"PASS"})
        self.assertEqual(p["digests"]["record_sha256"],canonical_digest(self.r))
        self.assertEqual(p,create_report(copy.deepcopy(self.r),copy.deepcopy(self.f)))

    def test_allow_only_does_not_pass_deny_control(self):
        self.f["operations"].pop()
        self.r["decisions"].pop()
        self.r["effects"][0]["seq"]=2
        self.r["fixture_sha256"]=canonical_digest(self.f)
        self.check(create_report(seal(self.r),self.f),"PASS")
        states=self.check(create_report(self.r,self.f),"PASS")
        self.assertEqual(states["AC-AUTH-02"],"NOT_EVALUATED")
        self.assertEqual(states["AC-TIME-01"],"PASS")

    def test_deny_only_does_not_pass_effect_controls(self):
        self.f["operations"].pop(0)
        self.r["decisions"].pop(0)
        self.r["decisions"][0]["seq"]=1
        self.r["effects"]=[]
        self.r["fixture_sha256"]=canonical_digest(self.f)
        states=self.check(create_report(seal(self.r),self.f),"PASS")
        self.assertEqual(states["AC-AUTH-02"],"PASS")
        self.assertEqual(states["AC-TIME-01"],"NOT_EVALUATED")
        self.assertEqual(states["AC-AUTH-01"],"NOT_EVALUATED")

    def test_incomplete_no_positive_coverage(self):
        self.r["terminal"]=None
        p=create_report(self.r,self.f)
        states=self.check(p,"INCONCLUSIVE")
        self.assertEqual(states["AC-EVID-01"],"INCONCLUSIVE")
        self.assertEqual(p["coverage"]["PASS"],0)

    def test_mixed_violation_and_gap(self):
        self.r["effects"].append({"op":"b","tool":"write","seq":4})
        self.r["terminal"]=None
        p=create_report(self.r,self.f)
        states=self.check(p,"FAIL")
        self.assertEqual(states["AC-AUTH-02"],"FAIL")
        self.assertEqual(states["AC-EVID-01"],"INCONCLUSIVE")
        self.assertEqual(p["coverage"]["PASS"],0)

    def test_ambiguous_policy_violation_has_no_positive_coverage(self):
        self.r["decisions"].append({"op":"a","tool":"read","decision":"deny","seq":4})
        seal(self.r)
        p=create_report(self.r,self.f)
        states=self.check(p,"FAIL")
        self.assertEqual(states["AC-POL-01"],"FAIL")
        self.assertEqual(states["AC-EVID-02"],"INCONCLUSIVE")
        self.assertEqual(p["coverage"]["PASS"],0)

    def test_unbound_and_invalid_input(self):
        self.r["fixture_sha256"]="0"*64
        p=create_report(self.r,self.f)
        self.assertEqual(self.check(p,"INCONCLUSIVE")["AC-EVID-05"],"INCONCLUSIVE")
        self.assertIsNone(p["digests"])
        p=invalid_input_report()
        self.check(p,"INCONCLUSIVE")
        self.assertTrue(p["input_error"])
        self.assertEqual(p["coverage"]["NOT_EVALUATED"],16)

    def test_unknown_diagnostic_never_silently_passes(self):
        for verdict,key in [("FAIL","violations"),("INCONCLUSIVE","gaps")]:
            result={"verdict":"PASS","violations":[],"gaps":[]}
            result[key]=["<script>unmapped</script>"]
            with patch("agentcheck.reporting.verify_v05",return_value=result):
                p=create_report(self.r,self.f)
            self.check(p,verdict)
            self.assertTrue(p["unmapped_diagnostic"])
            self.assertNotIn("unmapped</script>",json.dumps(p))
            self.assertEqual(p["coverage"]["PASS"],0)

    def test_html_is_byte_stable_across_json_object_order(self):
        fail = copy.deepcopy(self.r)
        fail["effects"].append({"op":"b","tool":"write","seq":4})
        fail["terminal"] = None
        incomplete = copy.deepcopy(self.r)
        incomplete["terminal"] = None
        for p, verdict in [(create_report(self.r,self.f),"PASS"),
                           (create_report(fail,self.f),"FAIL"),
                           (create_report(incomplete,self.f),"INCONCLUSIVE"),
                           (invalid_input_report(),"INCONCLUSIVE")]:
            with self.subTest(verdict=verdict, input_error=p["input_error"]):
                self.check(p,verdict)
                original = render_html(p).encode("utf-8")
                canonical = json.loads(json.dumps(p,sort_keys=True,separators=(",",":")))
                self.assertEqual(original,render_html(canonical).encode("utf-8"))
                reordered = copy.deepcopy(p)
                for key in ("coverage","digests"):
                    if reordered[key] is not None:
                        reordered[key] = dict(reversed(list(reordered[key].items())))
                self.assertEqual(original,render_html(reordered).encode("utf-8"))
                self.assertIn(b"PASS: ",original)
                self.assertLess(original.index(b"PASS: "),original.index(b"FAIL: "))
                if p["digests"] is not None:
                    self.assertLess(original.index(b"<dt>fixture_sha256"),original.index(b"<dt>record_sha256"))
                else:
                    self.assertIn(b"Not available.",original)

    def test_html_escapes_dynamic_fields(self):
        p=create_report(self.r,self.f)
        p["controls"][0]["title"]='<script>alert("x")</script>'
        p["limitations"].append('<img src=x onerror="boom">')
        html=render_html(p)
        self.assertNotIn("<script>",html)
        self.assertNotIn("<img",html)
        self.assertIn("&lt;script&gt;",html)
        self.assertIn("default-src 'none'",html)
        self.assertIn("Verdict: PASS",html)

    def test_no_raw_identifiers_or_payloads(self):
        self.r["decisions"].append({"raw":"synthetic-secret-should-not-print"})
        p=create_report(self.r,self.f)
        self.check(p,"INCONCLUSIVE")
        for output in (json.dumps(p),render_html(p)):
            self.assertNotIn("synthetic-secret-should-not-print",output)

    def test_cli_json_html_and_invalid_input(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            (p/"f").write_text(json.dumps(self.f))
            cmd=[sys.executable,"-m","agentcheck.cli","report","--fixture",str(p/"f"),"--record",str(p/"r")]
            fail=copy.deepcopy(self.r);fail["effects"][0]["tool"]="wrong";seal(fail)
            incomplete=copy.deepcopy(self.r);incomplete["terminal"]=None
            for rec,verdict,code in [(self.r,"PASS",0),(fail,"FAIL",1),(incomplete,"INCONCLUSIVE",2)]:
                (p/"r").write_text(json.dumps(rec))
                for fmt in ("json","html"):
                    out=subprocess.run(cmd+["--format",fmt],capture_output=True,text=True,timeout=10)
                    self.assertEqual(out.returncode,code,out.stderr)
                    if fmt=="json": self.check(json.loads(out.stdout),verdict)
                    else: self.assertIn("Verdict: "+verdict,out.stdout)
            (p/"r").write_text('{"duplicate":1,"duplicate":2}')
            out=subprocess.run(cmd,capture_output=True,text=True,timeout=10)
            self.assertEqual(out.returncode,2)
            self.assertTrue(json.loads(out.stdout)["input_error"])
