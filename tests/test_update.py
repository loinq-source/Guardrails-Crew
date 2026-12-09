"""scripts/update: tìm tag mới nhất, cập nhật đúng chỗ đã cài, không hạ bản, bỏ qua tag lạ."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPDATE, INSTALL = ROOT / "scripts" / "update", ROOT / "scripts" / "install"


def git(*args, cwd):
    return subprocess.run(["git", "-c", "user.email=t@example.com", "-c", "user.name=t", *args], cwd=cwd, check=True, capture_output=True, text=True)


def py(script, *args):
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True)


class UpdateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        base = Path(cls._tmp.name)
        cls.remote = base / "remote"
        # bản "phát hành" 9.9.9 làm từ chính repo này, kèm vài tag không hợp lệ phải bị bỏ qua
        git("clone", "-q", str(ROOT), str(cls.remote), cwd=base)
        for d in ("scripts", "plugins"):  # bản "phát hành" mang cả phần đang sửa chưa commit, để test đúng mã hiện tại
            shutil.copytree(ROOT / d, cls.remote / d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / "departments.json", cls.remote / "departments.json")
        (cls.remote / "VERSION").write_text("9.9.9\n")
        git("add", "-A", cwd=cls.remote)
        git("commit", "-qam", "bump", cwd=cls.remote)
        for t in ("v9.9.9", "v10.0.0-rc1", "latest", "v9.9"):
            git("tag", t, cwd=cls.remote)
        cls.url = "file://" + str(cls.remote)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        self._h = tempfile.TemporaryDirectory()
        self.home = Path(self._h.name)

    def tearDown(self):
        self._h.cleanup()

    def install_project(self, dept="product"):
        self.proj = self.home / "proj"
        self.proj.mkdir(exist_ok=True)
        if not (self.proj / ".git").exists():
            git("init", "-q", cwd=self.proj)
        r = py(INSTALL, "--dept", dept, "--target", str(self.proj), "--dev", "--home", str(self.home))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def update(self, *flags):
        return py(UPDATE, *flags, "--home", str(self.home), "--target", str(self.proj), "--repo", self.url)

    def lock(self):
        return json.loads((self.proj / ".claude" / "crew.lock.json").read_text())

    def test_nothing_installed(self):
        self.proj = self.home
        r = self.update()
        self.assertEqual(r.returncode, 1)
        self.assertIn("Chưa cài", r.stdout)

    def test_check_and_dry_run_change_nothing(self):
        self.install_project()
        before = self.lock()
        for flag in ("--check", "--dry-run"):
            r = self.update(flag)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("v9.9.9", r.stdout)  # bỏ qua v10.0.0-rc1, latest, v9.9
            self.assertEqual(self.lock(), before)
            self.assertFalse((self.home / ".gc").exists())

    def test_updates_to_latest_tag_and_keeps_departments(self):
        self.install_project("product")
        self.assertEqual(py(INSTALL, "--dept", "data", "--target", str(self.proj), "--dev", "--home", str(self.home), "--no-app").returncode, 0)
        r = self.update()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        lock = self.lock()
        self.assertEqual(lock["version"], "9.9.9")
        self.assertEqual((lock["depts"], sorted(lock["roles"])), (["data", "product"], ["ba", "da", "pm", "ux"]))
        self.assertEqual((self.home / ".gc" / "VERSION").read_text().strip(), "9.9.9")
        self.assertFalse((self.home / ".gc.new").exists())
        self.assertIn("đã mới nhất", self.update("--check").stdout)
        self.assertTrue((self.proj / "QUESTIONS.md").exists())

    def test_old_lock_with_only_roles_is_mapped_to_its_department(self):
        self.install_project("product")
        p = self.proj / ".claude" / "crew.lock.json"
        data = json.loads(p.read_text())
        data.pop("depts")
        data["roles"] = ["ba"]
        p.write_text(json.dumps(data))
        r = self.update()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((self.lock()["depts"], sorted(self.lock()["roles"])), (["product"], ["ba", "pm", "ux"]))

    def test_old_user_level_install_is_not_updated_and_points_to_reinstall(self):
        self.proj = self.home / "elsewhere"
        self.proj.mkdir()
        claude = self.home / ".claude"
        claude.mkdir()
        (claude / "crew.lock.json").write_text(json.dumps({"version": "1.0.0", "scope": "user", "roles": ["ba"]}))
        r = self.update()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("không còn được hỗ trợ", r.stdout)
        self.assertEqual(json.loads((claude / "crew.lock.json").read_text())["version"], "1.0.0")

    def test_registers_app_commands_from_final_path_not_temp_dir(self):
        self.install_project()
        proj = self.proj
        log = self.home / "claude.log"
        fake = self.home / "fake-claude"
        fake.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\n')
        fake.chmod(0o755)
        r = subprocess.run([sys.executable, str(UPDATE), "--home", str(self.home), "--target", str(proj), "--repo", self.url],
                           capture_output=True, text=True, env={**os.environ, "CLAUDE_BIN": str(fake)})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(log.exists(), r.stdout + r.stderr)
        calls = log.read_text().splitlines()
        self.assertIn(f"plugin marketplace add {self.home.resolve()}/.gc", calls)
        self.assertFalse(any(".gc.new" in c for c in calls), calls)

    def test_never_downgrades(self):
        self.install_project()
        p = self.proj / ".claude" / "crew.lock.json"
        data = json.loads(p.read_text())
        data["version"] = "99.0.0"
        p.write_text(json.dumps(data))
        r = self.update()
        self.assertEqual(r.returncode, 0)
        self.assertIn("bỏ qua", r.stdout)
        self.assertEqual(self.lock()["version"], "99.0.0")
        self.assertFalse((self.home / ".gc").exists())


if __name__ == "__main__":
    unittest.main()
