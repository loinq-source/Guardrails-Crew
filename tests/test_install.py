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
            r = run(["--roles", "backend"], copy)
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
            base = [sys.executable, str(INSTALL), "--roles", "backend", "--dev", "--dry-run", "--home", d]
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
            with tempfile.TemporaryDirectory() as home:
                r = run(["--roles", "ba,cs", "--target", d, "--dev", "--home", home])
            self.assertTrue((Path(d) / ".claude" / "bin" / "cc-ba").exists(), r.stdout + r.stderr)
            self.assertIn("==> Kiểm tra", r.stdout)

    def test_shims_make_commands_runnable_from_anywhere(self):
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as proj:
            subprocess.run(["git", "init", "-q", proj], check=True)
            sub = Path(proj) / "src" / "deep"
            sub.mkdir(parents=True)
            foreign = Path(home) / ".local" / "bin" / "cc-ba"
            foreign.parent.mkdir(parents=True)
            foreign.write_text("#!/bin/sh\necho của người dùng\n")
            r = run(["--roles", "ba,qa", "--target", proj, "--dev", "--home", home])
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("của người dùng", foreign.read_text())  # không ghi đè file không phải của mình
            self.assertIn("Bỏ qua", r.stdout)
            shim = Path(home) / ".local" / "bin" / "cc-qa"
            self.assertTrue(shim.exists() and os.access(shim, os.X_OK))
            self.assertIn("chưa có trong PATH", r.stdout)
            env = {**os.environ, "CLAUDE_BIN": "/bin/echo", "HOME": home}
            out = subprocess.run([str(shim)], cwd=sub, capture_output=True, text=True, env=env)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn("--plugin-dir", out.stdout)
            out = subprocess.run([str(shim)], cwd=home, capture_output=True, text=True, env=env)  # ngoài dự án và chưa cài public
            self.assertNotEqual(out.returncode, 0)
            self.assertIn("không thấy guardrails-crew", out.stderr)

    def test_registers_app_commands_through_claude_cli(self):
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as proj:
            subprocess.run(["git", "init", "-q", proj], check=True)
            log = Path(home) / "claude.log"
            fake = Path(home) / "fake-claude"
            fake.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\n')
            fake.chmod(0o755)
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "install"), "--roles", "ba", "--target", proj, "--dev", "--home", home],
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
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "install"), "--roles", "ba", "--target", proj, "--dev", "--home", home, "--no-app"],
                               capture_output=True, text=True, env={**os.environ, "CLAUDE_BIN": str(fake)})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertFalse((Path(home) / "claude.log").exists())

    def test_no_app_registration_in_test_mode_without_claude_bin(self):
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as proj:
            subprocess.run(["git", "init", "-q", proj], check=True)
            env = {k: v for k, v in os.environ.items() if k != "CLAUDE_BIN"}
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "install"), "--roles", "ba", "--target", proj, "--dev", "--home", home],
                               capture_output=True, text=True, env=env)
            self.assertNotIn("/crew:*", r.stdout)

    def test_public_installs_into_home_not_project(self):
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as proj:
            subprocess.run(["git", "init", "-q", proj], check=True)
            r = run(["--scope", "public", "--roles", "ba,qa", "--home", home, "--dev"])
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertTrue((Path(home) / ".claude" / "bin" / "cc-ba").exists())
            self.assertTrue((Path(home) / ".claude" / "settings.json").exists())
            self.assertFalse((Path(home) / ".claude" / "bin" / "cc-auto").exists())
            self.assertFalse((Path(proj) / ".claude").exists())
            self.assertIn("==> Kiểm tra", r.stdout)

    def test_public_dry_run_and_uninstall(self):
        with tempfile.TemporaryDirectory() as home:
            run(["--scope", "public", "--roles", "ba", "--home", home, "--dev", "--dry-run"])
            self.assertFalse((Path(home) / ".claude").exists())
            run(["--scope", "public", "--roles", "ba", "--home", home, "--dev"])
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "setup"), "user", "--uninstall", "--home", home], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertFalse((Path(home) / ".claude" / "crew").exists())
            self.assertFalse((Path(home) / ".claude" / "bin" / "cc-ba").exists())

    def test_public_keeps_users_own_settings(self):
        with tempfile.TemporaryDirectory() as home:
            sp = Path(home) / ".claude" / "settings.json"
            sp.parent.mkdir()
            mine = {"theme": "dark", "permissions": {"deny": ["Read(secret-x)"], "allow": ["Bash(ls:*)"]},
                    "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo mine"}]}]}}
            sp.write_text(json.dumps(mine))
            run(["--scope", "public", "--roles", "ba", "--home", home, "--dev"])
            during = json.loads(sp.read_text())
            self.assertEqual(during["theme"], "dark")
            self.assertIn("Stop", during["hooks"])
            self.assertIn("Read(secret-x)", during["permissions"]["deny"])
            subprocess.run([sys.executable, str(ROOT / "scripts" / "setup"), "user", "--uninstall", "--home", home], check=True, capture_output=True)
            self.assertEqual(json.loads(sp.read_text()), mine)

    def test_uninstall_script_public_and_local(self):
        un = ROOT / "scripts" / "uninstall"
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as proj:
            subprocess.run(["git", "init", "-q", proj], check=True)
            run(["--scope", "public", "--roles", "ba", "--home", home, "--dev"])
            run(["--scope", "local", "--roles", "ba", "--target", proj, "--dev", "--home", home])
            dry = run(["--scope", "public", "--home", home, "--dry-run"], un)
            self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
            self.assertTrue((Path(home) / ".claude" / "crew").exists())
            self.assertEqual(run(["--scope", "public", "--home", home], un).returncode, 0)
            self.assertFalse((Path(home) / ".claude" / "crew").exists())
            self.assertTrue((Path(proj) / ".claude" / "crew").exists())
            self.assertEqual(run(["--scope", "local", "--target", proj], un).returncode, 0)
            self.assertFalse((Path(proj) / ".claude" / "crew").exists())
            self.assertTrue((Path(proj) / "QUESTIONS.md").exists())

    def test_uninstall_public_rejects_target(self):
        self.assertEqual(run(["--scope", "public", "--target", "/x"], ROOT / "scripts" / "uninstall").returncode, 2)

    def test_public_rejects_project_only_flags(self):
        r = run(["--scope", "public", "--roles", "ba", "--leader", "@x/y", "--dev"])
        self.assertEqual(r.returncode, 2)

    def test_non_interactive_defaults_to_local(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            r = run(["--roles", "ba", "--target", d, "--dev", "--dry-run"])
            self.assertIn("Cài local", r.stdout)


if __name__ == "__main__":
    unittest.main()
