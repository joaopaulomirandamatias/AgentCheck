"""Exercise real pip offline against a synthetic wheel, not a real target."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

WRAPPER = Path(__file__).with_name('run-clean-pip.sh')


class CleanPipTests(unittest.TestCase):
    def test_ambient_dry_run_and_config_cannot_skip_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wheel = root / 'ac_synthetic-1.0-py3-none-any.whl'
            dist = 'ac_synthetic-1.0.dist-info'
            with zipfile.ZipFile(wheel, 'w') as z:
                z.writestr('ac_synthetic.py', 'VALUE = 1\n')
                z.writestr(f'{dist}/METADATA', 'Metadata-Version: 2.1\nName: ac-synthetic\nVersion: 1.0\n')
                z.writestr(f'{dist}/WHEEL', 'Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n')
                z.writestr(f'{dist}/RECORD', '')
            config = root / 'pip.conf'
            config.write_text('[install]\ndry-run = true\n', encoding='utf-8')
            env = {k: v for k, v in os.environ.items() if not k.startswith('PIP_')}
            for i, poison in enumerate(({'PIP_DRY_RUN': '1', 'PIP_CONFIG_FILE': os.devnull},
                           {'PIP_CONFIG_FILE': str(config)})):
                with self.subTest(poison=tuple(poison)):
                    before = root / f'before-{i}'
                    after = root / f'after-{i}'
                    args = ['install', '--no-index', '--no-deps', '--no-cache-dir', '--target']
                    bad = subprocess.run([sys.executable, '-m', 'pip', *args, str(before), str(wheel)],
                                         env=env | poison, capture_output=True, timeout=30)
                    self.assertEqual(bad.returncode, 0, bad.stderr.decode(errors='replace'))
                    self.assertFalse((before / 'ac_synthetic.py').exists())
                    good = subprocess.run(['bash', str(WRAPPER), *args, str(after), str(wheel)],
                                          env=env | poison, capture_output=True, timeout=30)
                    self.assertEqual(good.returncode, 0, good.stderr.decode(errors='replace'))
                    self.assertEqual((after / 'ac_synthetic.py').read_text(), 'VALUE = 1\n')


if __name__ == '__main__':
    unittest.main()
