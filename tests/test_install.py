import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "scripts" / "install"


def run(args, script=INSTALL):
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True)


class InstallTest(unittest.TestCase):
    def test_refuses_untagged_clone(self):
        with tempfile.TemporaryDirectory() as d:
            copy = Path(d) / "scripts" / "install"
            copy.parent.mkdir()
            shutil.copy(INSTALL, copy)
            r = run(["--roles", "backend"], copy)
            self.assertEqual(r.returncode, 2)
            self.assertIn("đúng một tag", r.stderr)

    def test_requires_roles(self):
        self.assertNotEqual(run([]).returncode, 0)

    def test_dev_dry_run_changes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            r = run(["--roles", "backend,ba", "--target", d, "--dev", "--dry-run"])
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("setup", r.stdout)
            self.assertFalse((Path(d) / ".claude").exists())

    def test_dev_install_then_doctor(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            r = run(["--roles", "ba,cs", "--target", d, "--dev"])
            self.assertTrue((Path(d) / ".claude" / "bin" / "cc-ba").exists(), r.stdout + r.stderr)
            self.assertIn("==> Kiểm tra", r.stdout)


if __name__ == "__main__":
    unittest.main()
