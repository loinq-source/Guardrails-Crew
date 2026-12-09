"""Lệnh /crew:* cho ứng dụng: bật vai trò, trạng thái, chặn đầu vào xấu; mọi skill chỉ người dùng gõ mới chạy."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CREW = ROOT / "plugins" / "crew"
TOOL = CREW / "scripts" / "crew-tool.py"


def tool(*args, project, home):
    return subprocess.run([sys.executable, str(TOOL), *args, "--project", str(project), "--home", str(home)], capture_output=True, text=True)


class CrewToolTest(unittest.TestCase):
    def setUp(self):
        self._p, self._h = tempfile.TemporaryDirectory(), tempfile.TemporaryDirectory()
        self.p, self.h = Path(self._p.name), Path(self._h.name)

    def tearDown(self):
        self._p.cleanup()
        self._h.cleanup()

    def enabled(self):
        return json.loads((self.p / ".claude" / "settings.local.json").read_text())["enabledPlugins"]

    def test_role_enables_one_role_and_common_keeps_other_settings(self):
        sl = self.p / ".claude" / "settings.local.json"
        sl.parent.mkdir()
        sl.write_text(json.dumps({"theme": "dark", "enabledPlugins": {"other@mk": True}}))
        r = tool("role", "be", project=self.p, home=self.h)
        self.assertEqual(r.returncode, 0, r.stderr)
        e = self.enabled()
        self.assertTrue(e["role-backend@guardrails-crew"])
        self.assertTrue(e["common@guardrails-crew"])
        self.assertFalse(e["role-qa@guardrails-crew"])
        self.assertTrue(e["other@mk"])
        self.assertEqual(json.loads(sl.read_text())["theme"], "dark")
        tool("role", "qa", project=self.p, home=self.h)
        e = self.enabled()
        self.assertTrue(e["role-qa@guardrails-crew"])
        self.assertFalse(e["role-backend@guardrails-crew"])

    def test_role_off_disables_all_roles_keeps_common(self):
        tool("role", "ba", project=self.p, home=self.h)
        tool("role", "off", project=self.p, home=self.h)
        e = self.enabled()
        self.assertFalse(any(v for k, v in e.items() if k.startswith("role-")))
        self.assertTrue(e["common@guardrails-crew"])

    def test_bad_inputs_rejected(self):
        for args in (("role", "../x"), ("role", "hacker"), ("role",), ("install", "be;rm -rf /"), ("install", "nonexist"),
                     ("install",), ("uninstall", "be"), ("update", "be"), ("update", "x;y"), ("auto", "--bad"), ("auto", "be", "qa"), ("auto", "x;y")):
            with self.subTest(args=args):
                self.assertNotEqual(tool(*args, project=self.p, home=self.h).returncode, 0)
        self.assertFalse((self.p / ".claude").exists())

    def test_status_before_and_after_install(self):
        r = tool("status", project=self.p, home=self.h)
        self.assertIn("chưa cài", r.stdout)
        subprocess.run([sys.executable, str(ROOT / "scripts" / "setup"), "user", "--roles", "ba", "--home", str(self.h)], check=True, capture_output=True)
        r = tool("status", project=self.p, home=self.h)
        self.assertIn("đã cài", r.stdout)

    def _installed_project(self, roles=("backend", "ba"), tasks="- [ ] làm việc A\n- [x] xong\n"):
        (self.p / ".claude").mkdir()
        (self.p / ".claude" / "crew.lock.json").write_text(json.dumps({"version": "1.0.0", "roles": list(roles)}))
        for r in ("backend", "ba"):
            d = self.p / ".claude" / "crew" / "plugins" / f"role-{r}"
            d.mkdir(parents=True)
            (d / "scope.json").write_text(json.dumps({}))
        (self.p / ".claude" / "crew" / "departments.json").write_text((ROOT / "departments.json").read_text())
        if tasks is not None:
            (self.p / "TASKS.md").write_text(tasks)
        managed = self.h / "managed"
        managed.mkdir()
        (managed / "managed-settings.json").write_text("{}")
        return str(managed)

    def test_auto_prints_command_when_ready(self):
        managed = self._installed_project()
        r = tool("auto", "be", "--managed", managed, project=self.p, home=self.h)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("[THIẾU]", r.stdout)
        self.assertIn("cc-auto be", r.stdout)
        self.assertIn("1 việc", r.stdout)

    def test_auto_lists_every_missing_condition(self):
        r = tool("auto", "--all", "--managed", str(self.h / "none"), project=self.p, home=self.h)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertGreaterEqual(r.stdout.count("[THIẾU]"), 3)  # chưa cài, chưa có việc, chưa có gói quản trị
        self.assertNotIn("Mở terminal", r.stdout)

    def test_auto_department_needs_open_tasks(self):
        managed = self._installed_project(tasks="- [x] chỉ có việc đã xong\n")
        r = tool("auto", "san-pham", "--managed", managed, project=self.p, home=self.h)
        self.assertIn("san-pham", r.stdout)
        self.assertIn("TASKS.md chưa có việc", r.stdout)
        self.assertNotIn("Mở terminal", r.stdout)

    def test_auto_lists_departments_and_accepts_department_code(self):
        managed = self._installed_project()
        r = tool("auto", "ky-thuat", "--managed", managed, project=self.p, home=self.h)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("[THIẾU]", r.stdout)
        self.assertIn("ky-thuat (Kỹ thuật): backend", r.stdout)
        self.assertIn("san-pham (Sản phẩm): ba", r.stdout)
        self.assertIn("cc-auto ky-thuat", r.stdout)
        r = tool("auto", "du-lieu", "--managed", managed, project=self.p, home=self.h)  # phòng chưa cài nhân viên nào
        self.assertIn("[THIẾU] phòng du-lieu", r.stdout)
        self.assertNotIn("Mở terminal", r.stdout)
        r = tool("auto", "--managed", managed, project=self.p, home=self.h)
        self.assertIn("sẽ hỏi chọn phòng ban", r.stdout)

    def test_auto_rejects_role_not_installed(self):
        managed = self._installed_project(roles=("backend",))
        r = tool("auto", "ba", "--managed", managed, project=self.p, home=self.h)
        self.assertIn("[THIẾU] vai trò ba đã cài", r.stdout)

    def test_uninstall_and_doctor_need_downloaded_copy(self):
        self.assertEqual(tool("uninstall", project=self.p, home=self.h).returncode, 1)
        self.assertEqual(tool("doctor", project=self.p, home=self.h).returncode, 1)


class CrewSkillsTest(unittest.TestCase):
    def test_all_skills_user_only_and_complete(self):
        names = {p.parent.name for p in (CREW / "skills").glob("*/SKILL.md")}
        roles = {"be", "fe", "mb", "qa", "ops", "sec", "db", "lead", "ba", "ux", "da", "doc", "pm", "cs"}
        self.assertEqual(names, roles | {"status", "doctor", "install", "uninstall", "update", "off", "auto"})
        for n in names:
            text = (CREW / "skills" / n / "SKILL.md").read_text()
            with self.subTest(skill=n):
                self.assertIn("disable-model-invocation: true", text)
                self.assertIn("crew-tool.py", text)
                # lệnh trong skill bọc đường dẫn bằng dấu ", nên mẫu quyền phải khớp cả dạng đó
                self.assertIn('Bash(python3 *crew-tool.py" *)', text)

    def test_listed_in_marketplace(self):
        m = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        self.assertIn("crew", {p["name"] for p in m["plugins"]})


if __name__ == "__main__":
    unittest.main()
