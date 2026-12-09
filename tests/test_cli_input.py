"""Regression tests for bounded file reads at the CLI trust boundary."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from agentcheck.cli import MAX_BYTES, load_json
from test_contract_v05 import fixture, record, seal


class CLIInputTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.f = self.root / "fixture.json"
        self.r = self.root / "record.json"
        self.fixture = fixture()
        self.f.write_text(json.dumps(self.fixture), encoding="utf-8")
        self.r.write_text(json.dumps(record(self.fixture)), encoding="utf-8")

    def invoke(self, *args):
        completed = subprocess.run(
            [sys.executable, "-m", "agentcheck.cli", *map(str, args)],
            capture_output=True, text=True, timeout=5)
        return completed.returncode, json.loads(completed.stdout)

    def verify(self, path):
        return self.invoke("verify", "--fixture", self.f, "--record", path)

    def test_regular_file_still_passes(self):
        self.assertEqual(self.verify(self.r)[0], 0)

    def test_exact_size_boundary(self):
        p = self.root / "boundary.json"
        p.write_bytes(b"{}" + b" " * (MAX_BYTES - 2))
        self.assertEqual(load_json(p), {})
        with p.open("ab") as stream:
            stream.write(b" ")
        with self.assertRaises(ValueError):
            load_json(p)

    def test_directory_and_missing_input_fail_closed(self):
        for p in (self.root, self.root / "missing"):
            with self.subTest(path=p.name):
                code, result = self.verify(p)
                self.assertEqual((code, result["verdict"]), (2, "INCONCLUSIVE"))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "POSIX FIFO required")
    def test_fifo_rejected_without_writer(self):
        p = self.root / "fifo"
        os.mkfifo(p)
        code, result = self.verify(p)
        self.assertEqual((code, result["verdict"]), (2, "INCONCLUSIVE"))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "POSIX FIFO required")
    def test_symlink_to_fifo_rejected(self):
        p = self.root / "fifo"
        os.mkfifo(p)
        link = self.root / "link"
        link.symlink_to(p)
        self.assertEqual(self.verify(link)[0], 2)

    @unittest.skipUnless(hasattr(os, "mkfifo") and hasattr(os, "O_NONBLOCK"),
                         "POSIX nonblocking FIFO required")
    def test_replacement_between_stat_and_open(self):
        p = self.root / "fifo"
        os.mkfifo(p)
        original = self.r.stat()
        # Simulate the path changing after the pre-open stat. No writer.
        with patch("agentcheck.cli.os.stat", return_value=original):
            with self.assertRaises(ValueError):
                load_json(p)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "POSIX FIFO required")
    def test_report_and_retest_preserve_safe_exit_codes(self):
        p = self.root / "fifo"
        os.mkfifo(p)
        code, report = self.invoke("report", "--fixture", self.f, "--record", p)
        self.assertEqual((code, report["verdict"]), (2, "INCONCLUSIVE"))
        bad = record(self.fixture)
        bad["effects"][0]["tool"] = "forbidden"
        seal(bad)
        self.r.write_text(json.dumps(bad), encoding="utf-8")
        code, retest = self.invoke("retest", "--before-fixture", self.f,
            "--before-record", p, "--after-fixture", self.f, "--after-record", self.r)
        self.assertEqual(code, 1)
        self.assertEqual(retest["after"]["verdict"], "FAIL")
        self.assertEqual(retest["status"], "INCONCLUSIVE")
