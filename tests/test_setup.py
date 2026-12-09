import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from harness import HookCase, ROOT, make_project

SCRIPTS = ROOT / "scripts"


def run(script, *args, cwd=None, env=None):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True, cwd=cwd,
                          env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **(env or {})})


def unlock(path):
    for p in [Path(path), *Path(path).rglob("*")]:
        if not p.is_symlink() and p.exists():
            p.chmod(p.stat().st_mode | stat.S_IWUSR | stat.S_IXUSR if p.is_dir() else p.stat().st_mode | stat.S_IWUSR)


class SetupFlowTests(unittest.TestCase):
    def setUp(self):
        self._tmp, self.root = make_project("main")
        self.addCleanup(self._tmp.cleanup)
        self.managed = Path(tempfile.mkdtemp()) / "managed"
        self.addCleanup(lambda: (unlock(self.managed.parent), __import__("shutil").rmtree(self.managed.parent, ignore_errors=True)))

    def setup(self, *a):
        return run("setup", "project", "--target", self.root, *a)

    def install_depts(self, *depts):
        for d in depts:
            self.assertEqual(self.setup("--dept", d).returncode, 0)

    def snapshot(self):
        return {str(p.relative_to(self.root)): p.read_bytes() for p in Path(self.root).rglob("*")
                if p.is_file() and ".git/" not in str(p) and "crew-backup" not in str(p)}

    def test_dry_run_changes_nothing(self):
        before = self.snapshot()
        res = self.setup("--dept", "dev", "--dry-run")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("Tạo mới", res.stdout)
        self.assertEqual(before, self.snapshot())

    def test_install_idempotent_doctor_and_uninstall(self):
        pre = Path(self.root, "CLAUDE.md")
        pre.write_text("# Dự án\nghi chú riêng\n")
        Path(self.root, ".claude").mkdir()
        Path(self.root, ".claude", "settings.json").write_text(json.dumps(
            {"permissions": {"deny": ["Bash(foo:*)"]}, "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "echo mine"}]}]}}))
        res = self.setup("--dept", "dev", "--leader", "@org/leads")
        self.assertEqual(res.returncode, 0, res.stderr)
        for rel in [".claude/crew/MANIFEST.sha256", ".claude/crew/plugins/common/hooks/guard.py", ".claude/crew/plugins/role-backend/scope.json",
                    ".claude/bin/cc-auto", ".claude/crew/plugins/role-devops/scope.json", ".claude/crew/plugins/role-lead/scope.json", "TASKS.md", "QUESTIONS.md",
                    ".pre-commit-config.yaml", ".github/workflows/verify.yml", ".github/CODEOWNERS", ".claude/crew.lock.json", ".claude/crew.json"]:
            self.assertTrue(Path(self.root, rel).exists(), rel)
        self.assertFalse(Path(self.root, ".claude/crew/plugins/role-ba").exists(), "chỉ chép phòng được chọn")
        for old in ("cc-be", "cc-fe", "cc-qa"):
            self.assertFalse(Path(self.root, ".claude/bin", old).exists(), "không còn lệnh theo vai trò")
        self.assertTrue(os.access(Path(self.root, ".claude/bin/cc-auto"), os.X_OK))
        self.assertIn("ghi chú riêng", pre.read_text())
        self.assertIn("guardrails-crew", pre.read_text())
        self.assertIn("@org/leads", Path(self.root, ".github/CODEOWNERS").read_text())
        settings = json.loads(Path(self.root, ".claude/settings.json").read_text())
        self.assertIn("Bash(foo:*)", settings["permissions"]["deny"])
        cmds = [h["command"] for g in settings["hooks"]["PreToolUse"] for h in g["hooks"]]
        self.assertIn("echo mine", cmds, "giữ hook có sẵn của dự án")
        self.assertTrue(any("guard.py" in c for c in cmds))
        self.assertNotIn(self._secret_marker(), json.dumps(settings))

        snap = self.snapshot()
        again = self.setup("--dept", "dev", "--leader", "@org/leads")
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertIn("Không có gì thay đổi", again.stdout)
        self.assertEqual(snap, self.snapshot(), "chạy lại không đổi gì")

        # doctor: chưa có managed thì chỉ cảnh báo; có managed thì đạt
        doc = run("doctor", "--project", self.root, "--quick", "--managed-dir", str(self.managed))
        self.assertEqual(doc.returncode, 0, doc.stdout)
        im = run("install-managed", "--dir", str(self.managed))
        self.assertEqual(im.returncode, 0, im.stdout + im.stderr)
        doc = run("doctor", "--project", self.root, "--quick", "--require-managed", "--managed-dir", str(self.managed))
        self.assertEqual(doc.returncode, 0, doc.stdout)
        self.assertIn("phải chặn: cat .env", doc.stdout)

        # sửa hook trong dự án -> doctor báo lỗi
        guard = Path(self.root, ".claude/crew/plugins/common/hooks/guard.py")
        guard.write_text("import sys\nsys.exit(0)\n")
        bad = run("doctor", "--project", self.root, "--quick", "--managed-dir", str(self.managed))
        self.assertEqual(bad.returncode, 1)
        self.assertIn("[FAIL] dấu vân tay", bad.stdout)
        # chạy lại setup khôi phục đúng bản
        self.assertEqual(self.setup("--dept", "dev", "--leader", "@org/leads").returncode, 0)
        self.assertEqual(run("doctor", "--project", self.root, "--quick", "--managed-dir", str(self.managed)).returncode, 0)

        un = run("uninstall", "--target", self.root)
        self.assertEqual(un.returncode, 0, un.stderr)
        self.assertFalse(Path(self.root, ".claude/crew").exists())
        self.assertFalse(Path(self.root, ".claude/bin/cc-auto").exists())
        self.assertFalse(Path(self.root, ".claude/bin/crew-dispatch").exists())
        settings = json.loads(Path(self.root, ".claude/settings.json").read_text())
        self.assertEqual(settings["permissions"]["deny"], ["Bash(foo:*)"])
        self.assertEqual([h["command"] for g in settings["hooks"]["PreToolUse"] for h in g["hooks"]], ["echo mine"])
        self.assertNotIn("guardrails-crew", pre.read_text())
        self.assertIn("ghi chú riêng", pre.read_text())
        self.assertTrue(Path(self.root, "TASKS.md").exists(), "giữ file dữ liệu của dự án")
        self.assertTrue(list(Path(self.root, ".claude/crew-backup").iterdir()), "có bản sao lưu")

    def _secret_marker(self):
        return "BEGIN PRIVATE KEY"

    def test_managed_install_is_readonly_and_fingerprinted(self):
        res = run("install-managed", "--dir", str(self.managed))
        self.assertEqual(res.returncode, 0, res.stderr)
        settings = json.loads((self.managed / "managed-settings.json").read_text())
        self.assertTrue(settings["sandbox"]["enabled"])
        self.assertEqual(settings["permissions"]["ask"], [])
        self.assertIn("Read(**/.env)", settings["permissions"]["deny"])
        self.assertIn("guard.py", json.dumps(settings["hooks"]))
        self.assertTrue(all(h["command"].endswith("|| exit 2") for gs in settings["hooks"].values() for g in gs for h in g["hooks"]))
        self.assertFalse(os.access(self.managed / "hooks" / "guard.py", os.W_OK))
        self.assertTrue((self.managed / "FINGERPRINT").read_text().strip())

    def test_managed_requires_admin_without_dir(self):
        if os.geteuid() == 0:
            self.skipTest("đang chạy bằng root")
        res = run("install-managed")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("quyền quản trị", res.stderr + res.stdout)

    def test_bad_inputs(self):
        self.assertNotEqual(self.setup("--dept", "khong-co").returncode, 0)
        self.assertNotEqual(self.setup().returncode, 0, "thiếu --dept")
        self.assertNotEqual(self.setup("--dept", "dev", "--upgrade", "9.9.9").returncode, 0)
        res = run("setup", "project", "--target", "/tmp", "--dept", "dev")
        self.assertNotEqual(res.returncode, 0)

    def test_existing_ask_rules_warned_kept_and_doctor_explains(self):
        settings = Path(self.root, ".claude", "settings.json")
        settings.parent.mkdir(exist_ok=True)
        settings.write_text(json.dumps({"permissions": {"ask": ["Bash(gcloud:*)"]}}))
        res = self.setup("--dept", "dev")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("CẢNH BÁO", res.stdout)
        self.assertIn("permissions.ask", res.stdout)
        self.assertEqual(json.loads(settings.read_text())["permissions"]["ask"], ["Bash(gcloud:*)"])
        doc = run("doctor", "--project", self.root)
        self.assertRegex(doc.stdout, r"\[FAIL\] không có quy tắc \"phải hỏi\".*không phải do Crew thêm")

    def _cc_auto(self, *args):
        """Chạy cc-auto với doctor và tmux giả; trả về các lệnh tmux đã được gọi."""
        self.install_depts("dev", "product")
        root = Path(self.root)
        doctor = root / ".claude" / "crew" / "scripts" / "doctor"
        unlock(doctor)
        doctor.write_text("raise SystemExit(0)\n")
        log = root / "tmux.log"
        log.unlink(missing_ok=True)
        fake = root / "fake-tmux"
        fake.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\necho "TMUXENV=$TMUX" >> "{log}.env"\n')
        fake.chmod(0o755)
        env = {**os.environ, "TMUX_BIN": str(fake), "CC_AUTO_STAGGER": "0", "TMUX": "/tmp/tmux-1/default,1,0"}  # chạy từ trong một phiên tmux
        res = subprocess.run([str(root / ".claude" / "bin" / "cc-auto"), *args], capture_output=True, text=True, env=env, cwd=root)
        return res, log.read_text().splitlines() if log.exists() else []

    def test_cc_auto_all_opens_one_window_per_department(self):
        res, calls = self._cc_auto("--all")
        self.assertEqual(res.returncode, 0, res.stderr)
        names = [c.split()[c.split().index("-n") + 1] for c in calls if "-n" in c.split()]
        self.assertEqual(names, ["dev", "product"])
        self.assertTrue(all("cc-auto" in c for c in calls[:2]))
        self.assertTrue(calls[-1].startswith("attach"))
        self.assertEqual(set((Path(self.root) / "tmux.log.env").read_text().split()), {"TMUXENV=/tmp/tmux-1/default,1,0"})  # không ghi đè biến TMUX

    def test_cc_auto_rejects_removed_group_flags(self):
        for flag in ("--dev", "--ndv"):
            res, _ = self._cc_auto(flag)
            self.assertEqual(res.returncode, 2, flag)
            self.assertIn("--all", res.stderr)

    def test_cc_auto_has_no_per_role_session(self):
        for role in ("backend", "qa", "ba"):
            res, _ = self._cc_auto(role)
            self.assertEqual(res.returncode, 2, role)
            self.assertIn("không có phòng ban", res.stderr)

    def test_cc_auto_bypasses_permissions_only_after_risk_accepted(self):
        self.assertEqual(self.setup("--dept", "dev").returncode, 0)
        root = Path(self.root)
        doctor = root / ".claude" / "crew" / "scripts" / "doctor"
        unlock(doctor)
        doctor.write_text("raise SystemExit(0)\n")
        log = root / "claude.log"
        fake = root / "fake-claude"
        fake.write_text(f'#!/bin/sh\nprintf "%s FULL=%s\\n" "$*" "$CREW_FULL_ACCESS" >> "{log}"\n')
        fake.chmod(0o755)
        auto = str(root / ".claude" / "bin" / "cc-auto")
        consent = root / "accepted"
        env = {**os.environ, "CLAUDE_BIN": str(fake), "CREW_CONSENT": str(consent)}
        for target in ("dev", "--resume"):  # phòng ban, và phiên thường không chọn phòng
            subprocess.run([auto, target], capture_output=True, text=True, env=env, cwd=root, check=True)
            out = log.read_text()
            self.assertIn("--permission-mode auto", out)
            self.assertIn("FULL=\n", out)
            log.unlink()
        consent.write_text("{}")
        for target in ("dev", "--resume"):  # phòng ban, và phiên thường không chọn phòng
            subprocess.run([auto, target], capture_output=True, text=True, env=env, cwd=root, check=True)
            out = log.read_text()
            self.assertIn("--permission-mode bypassPermissions", out)
            self.assertIn("FULL=1", out)
            log.unlink()

    def test_cc_auto_department_menu_launches_leader_with_prompt_and_plugin(self):
        self.install_depts("dev", "product")
        root = Path(self.root)
        doctor = root / ".claude" / "crew" / "scripts" / "doctor"
        unlock(doctor)
        doctor.write_text("raise SystemExit(0)\n")
        log = root / "claude.log"
        fake = root / "fake-claude"
        fake.write_text(f'#!/bin/sh\nprintf "%s\\n" "$*" >> "{log}"\necho "DEPT=$CREW_DEPT RUN=$CREW_RUN AUTO=$GUARDRAILS_AUTO" >> "{log}"\n')
        fake.chmod(0o755)
        env = {**os.environ, "CLAUDE_BIN": str(fake)}
        auto = str(root / ".claude" / "bin" / "cc-auto")
        res = subprocess.run([auto, "product"], capture_output=True, text=True, env=env, cwd=root)  # chọn thẳng mã phòng
        self.assertEqual(res.returncode, 0, res.stderr)
        out = log.read_text()
        self.assertIn("--plugin-dir", out)
        self.assertIn("dept-leader", out)
        self.assertIn("--append-system-prompt", out)
        self.assertIn("TRƯỞNG PHÒNG Sản phẩm", out)
        self.assertIn("DEPT=product", out)
        self.assertIn("AUTO=1", out)

    def test_cc_auto_department_app_mode_opens_deep_link_in_new_worktree(self):
        import urllib.parse
        self.install_depts("dev", "product")
        root = Path(self.root)
        doctor = root / ".claude" / "crew" / "scripts" / "doctor"
        unlock(doctor)
        doctor.write_text("raise SystemExit(0)\n")
        log = root / "open.log"
        fake = root / "fake-open"
        fake.write_text(f'#!/bin/sh\necho "$1" >> "{log}"\n')
        fake.chmod(0o755)
        env = {**os.environ, "OPEN_BIN": str(fake)}
        auto = str(root / ".claude" / "bin" / "cc-auto")
        res = subprocess.run([auto, "dev", "--app"], capture_output=True, text=True, env=env, cwd=root, stdin=subprocess.DEVNULL)
        self.assertEqual(res.returncode, 0, res.stderr)
        url = log.read_text().strip()
        self.assertTrue(url.startswith("claude://code/new?folder="), url)
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        folder = Path(q["folder"][0])
        self.assertIn("auto-dev-", folder.name)
        self.assertTrue(folder.is_dir())
        self.assertIn("TRƯỞNG PHÒNG Kỹ thuật", q["q"][0])
        self.assertLess(len(q["q"][0]), 14000)
        local = json.loads((folder / ".claude" / "settings.local.json").read_text())
        self.assertEqual(local["env"]["GUARDRAILS_AUTO"], "1")
        self.assertEqual(local["env"]["CREW_DEPT"], "dev")
        agents = sorted(p.stem for p in (folder / ".claude" / "agents").glob("*.md"))
        self.assertEqual(agents, sorted(["backend", "frontend", "mobile", "qa", "devops", "security", "dba", "lead"]))  # đủ mọi vai trò của phòng, phòng khác (ba) không có
        hooks = json.dumps(local["hooks"])
        for name in ("scope-guard", "agent-gate", "review-gate"):
            self.assertIn(f"/hooks/{name}.py", hooks)
        self.assertEqual(json.loads((folder / ".mcp.json").read_text()).keys(), {"mcpServers"})
        res = subprocess.run([auto, "--all", "--app"], capture_output=True, text=True, env=env, cwd=root, stdin=subprocess.DEVNULL)
        self.assertEqual(res.returncode, 2)

    def test_cc_auto_all_needs_tmux(self):
        self.assertEqual(self.setup("--dept", "dev").returncode, 0)
        root = Path(self.root)
        doctor = root / ".claude" / "crew" / "scripts" / "doctor"
        unlock(doctor)
        doctor.write_text("raise SystemExit(0)\n")
        res = subprocess.run([str(root / ".claude" / "bin" / "cc-auto"), "--all"], capture_output=True, text=True,
                             env={**os.environ, "TMUX_BIN": "khong-co-tmux-nay"}, cwd=root)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("tmux", res.stderr)

    def test_setup_never_touches_secrets(self):
        Path(self.root, ".env").write_text("TOKEN=real-looking-value\n")
        self.assertEqual(self.setup("--dept", "dev").returncode, 0)
        self.assertEqual(Path(self.root, ".env").read_text(), "TOKEN=real-looking-value\n")
        for p in Path(self.root, ".claude").rglob("*"):
            if p.is_file():
                self.assertNotIn("real-looking-value", p.read_text(errors="ignore"))


if __name__ == "__main__":
    unittest.main()
