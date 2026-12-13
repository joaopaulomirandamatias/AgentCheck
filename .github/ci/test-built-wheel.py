"""Real offline pip installation of synthetic wheels with a build-time digest."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

INSTALLER = Path(__file__).with_name('install-built-wheel.sh')


def wheel_at(root, value):
    wheel = root / 'agentcheck-0.0.1-py3-none-any.whl'
    dist = 'agentcheck-0.0.1.dist-info'
    with zipfile.ZipFile(wheel, 'w') as z:
        z.writestr('ac_digest_fixture.py', f'VALUE = {value}\n')
        z.writestr(f'{dist}/METADATA', 'Metadata-Version: 2.1\nName: agentcheck\nVersion: 0.0.1\nProvides-Extra: test\n')
        z.writestr(f'{dist}/WHEEL', 'Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n')
        z.writestr(f'{dist}/RECORD', '')
    return wheel


class BuiltWheelTests(unittest.TestCase):
    def test_build_digest_is_enforced_by_pip_before_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            venv = root / 'venv'
            subprocess.run([sys.executable, '-m', 'venv', '--system-site-packages', '--without-pip', str(venv)], check=True, timeout=30)
            env = os.environ | {'PATH': str(venv / 'bin') + os.pathsep + os.environ['PATH']}
            site = subprocess.check_output([str(venv / 'bin/python'), '-c', 'import sysconfig; print(sysconfig.get_path("purelib"))'], text=True).strip()
            installed = Path(site) / 'ac_digest_fixture.py'
            wheels = root / 'wheel space #'
            wheels.mkdir()
            wheel = wheel_at(wheels, 1)
            manifest = wheels / 'wheel.sha256'
            original = wheel.read_bytes()
            digest = hashlib.sha256(original).hexdigest()
            manifest.write_text(digest + '\n', encoding='ascii')
            def run(*extra):
                return subprocess.run(['bash', str(INSTALLER), str(wheels), str(root / 'report.json'), *extra], env=env, capture_output=True, timeout=30)
            # A valid but changed wheel would be installable without the recorded digest.
            wheel_at(wheels, 2)
            bad = run()
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn(b'DO NOT MATCH THE HASHES', bad.stderr)
            self.assertFalse(installed.exists())
            self.assertFalse((root / 'report.json').exists())
            # The previous unbound install accepts the modified but valid archive.
            before = root / 'before'
            baseline = subprocess.run(['bash', str(INSTALLER.with_name('run-clean-pip.sh')),
                                       'install', '--no-index', '--no-deps', '--target', str(before), str(wheel)],
                                      env=env, capture_output=True, timeout=30)
            self.assertEqual(baseline.returncode, 0, baseline.stderr.decode(errors='replace'))
            self.assertEqual((before / 'ac_digest_fixture.py').read_text(), 'VALUE = 2\n')
            wheel.write_bytes(original)
            for extra in ((), ('--test-extra',)):
                with self.subTest(extra=extra):
                    good = run(*extra)
                    self.assertEqual(good.returncode, 0, good.stderr.decode(errors='replace'))
                    self.assertEqual(installed.read_text(), 'VALUE = 1\n')
            manifest.unlink()
            self.assertNotEqual(run().returncode, 0)
            manifest.write_text('invalid\n', encoding='ascii')
            self.assertNotEqual(run().returncode, 0)
            self.assertEqual(installed.read_text(), 'VALUE = 1\n')


if __name__ == '__main__':
    unittest.main()
