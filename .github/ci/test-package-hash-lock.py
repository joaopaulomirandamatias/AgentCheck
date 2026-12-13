#!/usr/bin/env python3
"""Offline regression tests for the package-job wheel hash lock."""
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile


class PackageHashLockTests(unittest.TestCase):
    def test_lock_exactly_covers_package_pins(self):
        root = Path(__file__).parent
        pins = [line for line in (root / "package-py312.txt").read_text(encoding="utf-8").splitlines()
                if line and not line.startswith("#")]
        lock = [line for line in (root / "package-py312-hashes.txt").read_text(encoding="utf-8").splitlines()
                if line and not line.startswith("#")]
        matches = [re.fullmatch(r"([a-z0-9-]+==[A-Za-z0-9.+!_]+) --hash=sha256:[0-9a-f]{64}", line)
                   for line in lock]
        self.assertTrue(all(matches))
        self.assertTrue(pins)
        self.assertEqual(len(pins), len(set(pins)))
        self.assertEqual([match.group(1) for match in matches], pins)

    def test_pip_hash_mode_rejects_tampered_wheel_offline(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            wheel = root / "agentcheck_hash_probe-1.0-py3-none-any.whl"
            dist = "agentcheck_hash_probe-1.0.dist-info"
            with zipfile.ZipFile(wheel, "w") as archive:
                archive.writestr(f"{dist}/METADATA", "Metadata-Version: 2.1\nName: agentcheck-hash-probe\nVersion: 1.0\n")
                archive.writestr(f"{dist}/WHEEL", "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n")
                archive.writestr(f"{dist}/RECORD", "")
            digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
            requirements = root / "requirements.txt"
            requirements.write_text(f"agentcheck-hash-probe==1.0 --hash=sha256:{digest}\n", encoding="utf-8")
            command = [sys.executable, "-m", "pip", "--isolated", "--disable-pip-version-check",
                       "install", "--dry-run", "--ignore-installed", "--no-index", "--no-deps",
                       "--only-binary=:all:", "--require-hashes", "--find-links", str(root),
                       "-r", str(requirements)]
            good = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertEqual(good.returncode, 0, good.stderr)
            with zipfile.ZipFile(wheel, "a") as archive:
                archive.writestr("tampered.txt", "synthetic changed bytes")
            bad = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("DO NOT MATCH THE HASHES", bad.stderr)


if __name__ == "__main__":
    unittest.main()
