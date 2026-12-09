"""Control metadata contracts; does not assert standards conformance."""
import ast
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from agentcheck.catalog import control_catalog, acs_mapping

ROOT=Path(__file__).resolve().parents[1]

class CatalogTests(unittest.TestCase):
    def test_snapshot_matches_packaged_catalog(self):
        self.assertEqual(control_catalog(),json.loads((ROOT/"controls/catalog-v0.2.json").read_text()))

    def test_all_diagnostics_catalogued(self):
        tree=ast.parse((ROOT/"src/agentcheck/contract_v05.py").read_text())
        codes={n.value for n in ast.walk(tree) if isinstance(n,ast.Constant)
               and isinstance(n.value,str) and re.fullmatch(r"AC-[A-Z]+-\d{2}",n.value)}
        ids=[c["id"] for c in control_catalog()["controls"]]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(codes,set(ids))

    def test_mapping_is_complete_and_nonconformant_claim_free(self):
        catalog=control_catalog()
        mapping=acs_mapping()
        self.assertIs(mapping["conformance_claim"],False)
        self.assertEqual(mapping["catalog_version"],catalog["version"])
        self.assertEqual(mapping["reference"]["release"],"0.1.6")
        ids=[x["id"] for x in mapping["controls"]]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(set(ids),{c["id"] for c in catalog["controls"]})
        for row in mapping["controls"]:
            self.assertIn(row["relation"],{"partial","local-only"})
            self.assertTrue(row["rationale"] and row["gap"])
            self.assertEqual(bool(row["references"]),row["relation"]=="partial")
        self.assertEqual({p["profile"] for p in mapping["profiles"]},
                         {"ACS-Core","ACS-Trace","ACS-Inspect","ACS-Inspect-Dynamic",
                          "ACS-Provenance","ACS-Crypto","ACS-Audit"})
        self.assertTrue(all(p["status"]=="not-claimed" and p["missing"] for p in mapping["profiles"]))
        self.assertNotEqual(mapping["reference"]["name"],mapping["separate_reference"]["name"])

    def test_cli_reads_packaged_metadata(self):
        for args,expected in [([],control_catalog()),(["--mapping"],acs_mapping())]:
            result=subprocess.run([sys.executable,"-m","agentcheck.cli","controls",*args],
                                  check=True,capture_output=True,text=True,timeout=10)
            self.assertEqual(json.loads(result.stdout),expected)
