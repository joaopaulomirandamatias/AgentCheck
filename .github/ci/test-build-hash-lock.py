#!/usr/bin/env python3
"""CI-only bootstrap/build lock and offline download integrity regressions."""
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile


class BuildHashLockTests(unittest.TestCase):
    def test_lock_matches_bootstrap_and_build_constraint(self):
        root = Path(__file__).parent
        for filename, expected in (
            ("bootstrap-py312-hashes.txt", "pip==26.3"),
            ("build-py312-hashes.txt", "setuptools==84.2.1"),
        ):
            with self.subTest(filename=filename):
                rows = [line for line in (root / filename).read_text(encoding="utf-8").splitlines()
                        if line and not line.startswith("#")]
                self.assertEqual(len(rows), 1)
                self.assertRegex(rows[0], r"^" + re.escape(expected) + r" --hash=sha256:[0-9a-f]{64}$")
        constraints = [line for line in (root / "build-py312.txt").read_text(encoding="utf-8").splitlines()
                       if line and not line.startswith("#")]
        self.assertEqual(constraints, ["setuptools==84.2.1"])

    def test_download_rejects_changed_wheel_offline(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            wheel = root / "agentcheck_build_probe-1.0-py3-none-any.whl"
            dist = "agentcheck_build_probe-1.0.dist-info"
            with zipfile.ZipFile(wheel, "w") as archive:
                archive.writestr(f"{dist}/METADATA", "Metadata-Version: 2.1\nName: agentcheck-build-probe\nVersion: 1.0\n")
                archive.writestr(f"{dist}/WHEEL", "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n")
                archive.writestr(f"{dist}/RECORD", "")
            digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
            lock = root / "lock.txt"
            lock.write_text(f"agentcheck-build-probe==1.0 --hash=sha256:{digest}\n", encoding="utf-8")
            command = [sys.executable, "-m", "pip", "--isolated", "--disable-pip-version-check",
                       "download", "--no-index", "--find-links", str(root), "--require-hashes",
                       "--only-binary=:all:", "--no-cache-dir", "-r", str(lock)]
            good = subprocess.run(command + ["--dest", str(root / "good")], capture_output=True, text=True, timeout=30)
            self.assertEqual(good.returncode, 0, good.stderr)
            self.assertEqual(hashlib.sha256((root / "good" / wheel.name).read_bytes()).hexdigest(), digest)
            with zipfile.ZipFile(wheel, "a") as archive:
                archive.writestr("tampered.txt", "synthetic change")
            bad = subprocess.run(command + ["--dest", str(root / "bad")], capture_output=True, text=True, timeout=30)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("DO NOT MATCH THE HASHES", bad.stderr)
            self.assertFalse((root / "bad" / wheel.name).exists())


if __name__ == "__main__":
    unittest.main()
