import json
import shutil
import os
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
            r = run(["--dept", "dev"], copy)
            self.assertEqual(r.returncode, 2)
            self.assertIn("đúng một tag", r.stderr)

    def test_tools_only_installs_every_missing_tool_with_homebrew(self):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "brew.log"
            brew = Path(d) / "bin" / "brew"
            brew.parent.mkdir()
            brew.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\n')
            brew.chmod(0o755)
            (brew.parent / "git").symlink_to(shutil.which("git"))  # install tự gọi git để biết tag
            r = subprocess.run([sys.executable, str(INSTALL), "--tools-only", "--dev"], capture_output=True, text=True,
                               env={**os.environ, "PATH": str(brew.parent)})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(log.read_text().split(), ["install", "gitleaks", "ruff", "actionlint", "zizmor", "semgrep", "pre-commit", "tmux", "gh"])
            dry = subprocess.run([sys.executable, str(INSTALL), "--tools-only", "--dev", "--dry-run"], capture_output=True, text=True,
                                 env={**os.environ, "PATH": str(brew.parent)})
            self.assertIn("dry-run", dry.stdout)
            self.assertEqual(len(log.read_text().splitlines()), 1)  # dry-run không gọi brew

    def test_risk_consent_file_is_written_only_when_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            consent = Path(d) / ".claude" / "crew-risk-accepted"
            base = [sys.executable, str(INSTALL), "--dept", "dev", "--dev", "--dry-run", "--home", d]
            subprocess.run(base + ["--accept-risk"], capture_output=True, text=True)
            self.assertFalse(consent.exists(), "dry-run không ghi gì")
            base = [sys.executable, str(INSTALL), "--tools-only", "--dev", "--home", d]
            self.assertEqual(subprocess.run(base, capture_output=True, text=True, stdin=subprocess.DEVNULL).returncode, 0)
            self.assertFalse(consent.exists(), "tools-only không hỏi")
            sys.path.insert(0, str(INSTALL.parent))
            import argparse
            import importlib.machinery, importlib.util
            loader = importlib.machinery.SourceFileLoader("crew_install", str(INSTALL))
            spec = importlib.util.spec_from_loader("crew_install", loader)
            mod = importlib.util.module_from_spec(spec)
            loader.exec_module(mod)
            ns = lambda **kw: argparse.Namespace(**{"home": d, "dry_run": False, "no_bypass": False, "accept_risk": False, **kw})
            mod.offer_risk(ns())  # stdin của test không phải terminal: không ghi
            self.assertFalse(consent.exists())
            mod.offer_risk(ns(accept_risk=True, no_bypass=True))
            self.assertFalse(consent.exists())
            mod.offer_risk(ns(accept_risk=True))
            self.assertTrue(consent.exists())
            self.assertIn("accepted_at", consent.read_text())

    def test_requires_dept_and_rejects_per_role_install(self):
        self.assertNotEqual(run([]).returncode, 0)
        for args in (["--roles", "backend"], ["--dept", "backend"], ["--scope", "public", "--dept", "dev"]):
            with self.subTest(args=args), tempfile.TemporaryDirectory() as d:
                subprocess.run(["git", "init", "-q", d], check=True)
                self.assertNotEqual(run([*args, "--target", d, "--dev", "--dry-run"]).returncode, 0)

    def test_dev_dry_run_changes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            r = run(["--dept", "dev", "--target", d, "--dev", "--dry-run"])
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("setup", r.stdout)
            self.assertFalse((Path(d) / ".claude").exists())

    def test_dev_install_then_doctor(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            with tempfile.TemporaryDirectory() as home:
                r = run(["--dept", "product", "--target", d, "--dev", "--home", home])
            self.assertTrue((Path(d) / ".claude" / "bin" / "cc-auto").exists(), r.stdout + r.stderr)
            bins = sorted(p.name for p in (Path(d) / ".claude" / "bin").iterdir())
            self.assertEqual(bins, ["cc-auto", "crew-dispatch"], "không còn lệnh theo vai trò (cc-ba...)")
            for role in ("ba", "ux", "pm"):  # cài phòng nào là có sẵn mọi vai trò của phòng đó
                self.assertTrue((Path(d) / ".claude" / "crew" / "plugins" / f"role-{role}" / "scope.json").exists(), role)
            lock = json.loads((Path(d) / ".claude" / "crew.lock.json").read_text())
            self.assertEqual((lock["depts"], sorted(lock["roles"])), (["product"], ["ba", "pm", "ux"]))
            self.assertIn("cc-auto product", r.stdout)
            self.assertIn("==> Kiểm tra", r.stdout)

    def test_shim_runs_cc_auto_from_anywhere_in_the_project(self):
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as proj:
            subprocess.run(["git", "init", "-q", proj], check=True)
            sub = Path(proj) / "src" / "deep"
            sub.mkdir(parents=True)
            foreign = Path(home) / ".local" / "bin" / "cc-auto"
            foreign.parent.mkdir(parents=True)
            foreign.write_text("#!/bin/sh\necho của người dùng\n")
            r = run(["--dept", "product", "--target", proj, "--dev", "--home", home])
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("của người dùng", foreign.read_text())  # không ghi đè file không phải của mình
            self.assertIn("Bỏ qua", r.stdout)
            foreign.unlink()
            r = run(["--dept", "product", "--target", proj, "--dev", "--home", home])
            shim = Path(home) / ".local" / "bin" / "cc-auto"
            self.assertTrue(shim.exists() and os.access(shim, os.X_OK))
            self.assertFalse((Path(home) / ".local" / "bin" / "cc-ba").exists())
            self.assertIn("chưa có trong PATH", r.stdout)
            env = {**os.environ, "HOME": home, "CLAUDE_BIN": "/bin/echo"}
            out = subprocess.run([str(shim)], cwd=sub, capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
            self.assertNotIn("không thấy guardrails-crew", out.stderr)  # tìm thấy dự án từ thư mục con; dừng ở doctor vì chưa có gói quản trị
            out = subprocess.run([str(shim)], cwd=home, capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
            self.assertNotEqual(out.returncode, 0)
            self.assertIn("không thấy guardrails-crew", out.stderr)

    def test_second_department_adds_to_the_first(self):
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as proj:
            subprocess.run(["git", "init", "-q", proj], check=True)
            for dept in ("product", "data"):
                r = run(["--dept", dept, "--target", proj, "--dev", "--home", home, "--no-app"])
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            lock = json.loads((Path(proj) / ".claude" / "crew.lock.json").read_text())
            self.assertEqual((lock["depts"], sorted(lock["roles"])), (["data", "product"], ["ba", "da", "pm", "ux"]))

    def test_registers_app_commands_through_claude_cli(self):
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as proj:
            subprocess.run(["git", "init", "-q", proj], check=True)
            log = Path(home) / "claude.log"
            fake = Path(home) / "fake-claude"
            fake.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\n')
            fake.chmod(0o755)
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "install"), "--dept", "product", "--target", proj, "--dev", "--home", home],
                               capture_output=True, text=True, env={**os.environ, "CLAUDE_BIN": str(fake)})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            calls = log.read_text().splitlines()
            self.assertIn(f"plugin marketplace add {ROOT}", calls)
            self.assertIn("plugin install crew@guardrails-crew --scope user", calls)
            self.assertIn("/crew:*", r.stdout)
            self.assertFalse(any("role-" in c or "common" in c for c in calls))  # chỉ bật lệnh, không bật hook vai trò cho mọi dự án

    def test_stale_marketplace_source_is_replaced_and_app_only_flag_works(self):
        with tempfile.TemporaryDirectory() as home:
            log = Path(home) / "claude.log"
            fake = Path(home) / "fake-claude"
            fake.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\n[ "$*" = "plugin marketplace list" ] && echo "  guardrails-crew\n    Source: Folder (/da/bi/xoa/.gc.new)"\nexit 0\n')
            fake.chmod(0o755)
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "install"), "--app-only", "--dev", "--home", home],
                               capture_output=True, text=True, env={**os.environ, "CLAUDE_BIN": str(fake)})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            calls = log.read_text().splitlines()
            self.assertLess(calls.index("plugin marketplace remove guardrails-crew"), calls.index(f"plugin marketplace add {ROOT}"))
            self.assertIn("plugin install crew@guardrails-crew --scope user", calls)

    def test_no_app_flag_skips_registration(self):
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as proj:
            subprocess.run(["git", "init", "-q", proj], check=True)
            fake = Path(home) / "fake-claude"
            fake.write_text(f'#!/bin/sh\necho "$@" >> "{home}/claude.log"\n')
            fake.chmod(0o755)
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "install"), "--dept", "product", "--target", proj, "--dev", "--home", home, "--no-app"],
                               capture_output=True, text=True, env={**os.environ, "CLAUDE_BIN": str(fake)})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertFalse((Path(home) / "claude.log").exists())

    def test_no_app_registration_in_test_mode_without_claude_bin(self):
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as proj:
            subprocess.run(["git", "init", "-q", proj], check=True)
            env = {k: v for k, v in os.environ.items() if k != "CLAUDE_BIN"}
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "install"), "--dept", "product", "--target", proj, "--dev", "--home", home],
                               capture_output=True, text=True, env=env)
            self.assertNotIn("/crew:*", r.stdout)

    def test_setup_user_install_is_gone(self):
        with tempfile.TemporaryDirectory() as home:
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "setup"), "user", "--dept", "product", "--home", home], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("không còn cài vào ~/.claude", r.stderr + r.stdout)
            self.assertFalse((Path(home) / ".claude").exists())

    def test_uninstall_local_keeps_project_files(self):
        un = ROOT / "scripts" / "uninstall"
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as proj:
            subprocess.run(["git", "init", "-q", proj], check=True)
            run(["--dept", "product", "--target", proj, "--dev", "--home", home])
            self.assertTrue((Path(proj) / ".claude" / "crew").exists())
            self.assertEqual(run(["--scope", "local", "--target", proj], un).returncode, 0)
            self.assertFalse((Path(proj) / ".claude" / "crew").exists())
            self.assertFalse((Path(proj) / ".claude" / "bin" / "cc-auto").exists())
            self.assertTrue((Path(proj) / "QUESTIONS.md").exists())

    def test_uninstall_public_rejects_target(self):
        self.assertEqual(run(["--scope", "public", "--target", "/x"], ROOT / "scripts" / "uninstall").returncode, 2)

    def test_non_interactive_defaults_to_local(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            r = run(["--dept", "product", "--target", d, "--dev", "--dry-run"])
            self.assertIn("Cài local", r.stdout)


if __name__ == "__main__":
    unittest.main()
