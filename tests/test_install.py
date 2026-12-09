import os, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class InstallSh(unittest.TestCase):
    def test_install_and_uninstall(self):
        home = Path(tempfile.mkdtemp())
        env = {**os.environ, "HOME": str(home)}
        r = subprocess.run([str(ROOT / "run-team.sh"), "--no-launch"], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        shim = home / ".local/bin/crewhub"
        self.assertTrue(shim.exists())
        self.assertFalse((home / ".claude").exists())  # không chạm vào cấu hình Claude
        out = subprocess.run([str(shim), "--help"], env=env, capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("dev", out.stdout)
        subprocess.run([str(ROOT / "run-team.sh"), "--no-launch"], env=env, check=True, capture_output=True)  # chạy lại được
        r = subprocess.run([str(ROOT / "run-team.sh"), "--uninstall"], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertFalse(shim.exists())

    def test_rejects_unknown_option(self):
        r = subprocess.run([str(ROOT / "run-team.sh"), "--x"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
