"""Hook lỗi hoặc mất thì phải chặn; plugin sinh ra phải nhất quán và đủ tên theo tài liệu."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from harness import PLUGINS, ROOT

TECH_ROLES = {
    "backend": {"hooks": {"ruff-after-edit", "pytest-related"}, "skills": {"new-endpoint", "db-migration", "api-contract"}, "agents": {"backend-reviewer"}},
    "frontend": {"hooks": {"eslint-after-edit", "vitest-related"}, "skills": {"new-component", "a11y-check", "api-client-sync"}, "agents": {"ui-reviewer"}},
    "mobile": {"hooks": {"mobile-lint"}, "skills": {"new-screen", "release-build", "store-checklist"}, "agents": {"mobile-reviewer"}},
    "qa": {"hooks": {"run-related-test", "stop-if-tests-red", "qa-scope-guard"}, "skills": {"write-tests", "repro-bug", "e2e-scenario"}, "agents": {"test-writer"}},
    "devops": {"hooks": {"workflow-lint", "require-sha-pin", "block-prod-cmd"}, "skills": {"bump-action", "dockerfile-review", "incident-runbook"}, "agents": {"infra-reviewer"}},
    "security": {"hooks": {"readonly-guard"}, "skills": {"threat-model", "audit-deps", "secret-sweep"}, "agents": {"security-reviewer"}},
    "dba": {"hooks": {"scope-guard"}, "skills": {"query-review", "index-advisor", "pipeline-check"}, "agents": {"sql-reviewer"}},
    "lead": {"hooks": {"readonly-guard"}, "skills": {"review-pr", "architecture-review", "release-notes"}, "agents": {"code-reviewer", "plan-reviewer"}},
}
COMMON_HOOKS = {"guard", "secret-scan", "prompt-secret-check", "audit-log", "verify-before-commit", "continue-backlog",
                "sensitive-read-block", "notify-leader", "config-watch", "integrity-check", "sql-guard"}


def hook_commands(plugin_dir):
    data = json.loads((plugin_dir / "hooks" / "hooks.json").read_text())
    for event, groups in data["hooks"].items():
        for grp in groups:
            for h in grp["hooks"]:
                yield event, h["command"]


def script_of(command):
    return command.split("/hooks/")[1].split('"')[0]


class FailClosedTests(unittest.TestCase):
    def plugin_dirs(self):
        return [d for d in sorted(PLUGINS.iterdir()) if (d / "hooks" / "hooks.json").exists()]

    def test_every_hook_command_is_wrapped(self):
        n = 0
        for d in self.plugin_dirs():
            for event, cmd in hook_commands(d):
                n += 1
                self.assertTrue(cmd.rstrip().endswith("|| exit 2"), f"{d.name} {event}: {cmd}")
        self.assertGreater(n, 20)

    def run_cmd(self, command, plugin_copy):
        env = {**os.environ, "CLAUDE_PLUGIN_ROOT": str(plugin_copy), "CLAUDE_PROJECT_DIR": str(plugin_copy)}
        return subprocess.run(["sh", "-c", command], input="{}", capture_output=True, text=True, env=env, cwd=plugin_copy)

    def test_deleted_missing_or_broken_hook_still_blocks(self):
        for d in self.plugin_dirs():
            for event, cmd in hook_commands(d):
                script = script_of(cmd)
                with tempfile.TemporaryDirectory() as tmp:
                    copy = Path(tmp) / d.name
                    shutil.copytree(d, copy)
                    target = copy / "hooks" / script
                    target.unlink()
                    self.assertEqual(self.run_cmd(cmd, copy).returncode, 2, f"{d.name}/{script} bị xoá phải chặn")
                    target.write_text("this is not python (\n")
                    self.assertEqual(self.run_cmd(cmd, copy).returncode, 2, f"{d.name}/{script} bị hỏng phải chặn")
                    target.write_text("import sys\nsys.exit(1)\n")
                    self.assertEqual(self.run_cmd(cmd, copy).returncode, 2, f"{d.name}/{script} thoát lỗi phải chặn")

    def test_deleted_lib_blocks(self):
        d = PLUGINS / "common"
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "common"
            shutil.copytree(d, copy)
            shutil.rmtree(copy / "hooks" / "lib")
            _, cmd = next(c for c in hook_commands(d) if script_of(c[1]) == "guard.py")
            self.assertEqual(self.run_cmd(cmd, copy).returncode, 2)

    def test_no_ask_rules_anywhere(self):
        for d in PLUGINS.iterdir():
            settings = d / "settings.json"
            if settings.exists():
                perms = json.loads(settings.read_text()).get("permissions", {})
                self.assertEqual(perms.get("ask", []), [], f"{d.name} không được có quy tắc ask")


class CompletenessTests(unittest.TestCase):
    def test_generated_files_are_up_to_date(self):
        res = subprocess.run(["python3", str(ROOT / "scripts" / "dev" / "build-roles.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_common_plugin_has_all_named_hooks_and_verify_skill(self):
        names = {script_of(c).removesuffix(".py") for _, c in hook_commands(PLUGINS / "common")}
        self.assertEqual(COMMON_HOOKS, names)
        for n in COMMON_HOOKS:
            self.assertTrue((PLUGINS / "common" / "hooks" / f"{n}.py").exists(), n)
        self.assertTrue((PLUGINS / "common" / "skills" / "verify" / "SKILL.md").exists())

    def test_technical_roles_have_everything_named_in_the_plan(self):
        for role, want in TECH_ROLES.items():
            d = PLUGINS / f"role-{role}"
            self.assertTrue((d / ".claude-plugin" / "plugin.json").exists(), role)
            hooks = {script_of(c).removesuffix(".py") for _, c in hook_commands(d)}
            self.assertTrue(want["hooks"] <= hooks, f"{role}: thiếu hook {want['hooks'] - hooks}")
            for h in hooks:
                self.assertTrue((d / "hooks" / f"{h}.py").exists(), f"{role}/{h}")
                self.assertTrue(os.access(d / "hooks" / f"{h}.py", os.X_OK), f"{role}/{h} chưa chmod +x")
            for s in want["skills"]:
                text = (d / "skills" / s / "SKILL.md").read_text()
                self.assertIn(f"name: {s}", text)
                self.assertRegex(text, r"description: .{40,}")
            for a in want["agents"]:
                text = (d / "agents" / f"{a}.md").read_text()
                self.assertRegex(text, r"tools: .+")
            self.assertTrue((d / "scope.json").exists() and (d / "settings.json").exists(), role)

    def test_readonly_agents_have_no_write_tools(self):
        for role, agent in [("backend", "backend-reviewer"), ("frontend", "ui-reviewer"), ("mobile", "mobile-reviewer"),
                            ("devops", "infra-reviewer"), ("security", "security-reviewer"), ("dba", "sql-reviewer"),
                            ("lead", "code-reviewer"), ("lead", "plan-reviewer")]:
            text = (PLUGINS / f"role-{role}" / "agents" / f"{agent}.md").read_text()
            tools = next(l for l in text.splitlines() if l.startswith("tools:"))
            for w in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
                self.assertNotIn(w, tools, f"{agent} không được có {w}")

    def test_shared_lib_copies_identical(self):
        src = (PLUGINS / "_shared" / "hooks" / "lib" / "guardlib.py").read_bytes()
        for lib in PLUGINS.glob("*/hooks/lib/guardlib.py"):
            self.assertEqual(lib.read_bytes(), src, str(lib))

    def test_marketplace_lists_every_plugin(self):
        mp = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        listed = {p["name"] for p in mp["plugins"]}
        on_disk = {d.name for d in PLUGINS.iterdir() if (d / ".claude-plugin" / "plugin.json").exists()}
        self.assertEqual(listed, on_disk)

    def test_no_real_secrets_in_repo(self):
        sys_path = str(PLUGINS / "_shared" / "hooks" / "lib")
        import sys
        sys.path.insert(0, sys_path)
        import guardlib
        for f in ROOT.rglob("*"):
            if f.is_file() and ".git" not in f.parts and f.suffix in (".py", ".json", ".md", ".yml", ".yaml", ".sh", ""):
                if f.stat().st_size < 2_000_000:
                    found = guardlib.scan_secrets(f.read_text(errors="replace"))
                    self.assertEqual(found, [], f"{f}: {found}")


if __name__ == "__main__":
    unittest.main()
