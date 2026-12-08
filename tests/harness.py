"""Tiện ích chung cho bộ kiểm thử hook (chỉ dùng unittest, không cần pytest)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGINS = ROOT / "plugins"


def sh(cwd, *args):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True)


def make_project(branch="agent/test", crew=None):
    """Tạo một repo git tạm. Trả về (TemporaryDirectory, đường dẫn thật)."""
    tmp = tempfile.TemporaryDirectory()
    root = os.path.realpath(tmp.name)
    sh(root, "git", "init", "-q", "-b", branch)
    sh(root, "git", "config", "user.email", "t@example.com")
    sh(root, "git", "config", "user.name", "t")
    Path(root, "README.md").write_text("x\n")
    sh(root, "git", "add", "README.md")
    sh(root, "git", "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "init")
    if crew is not None:
        Path(root, ".claude").mkdir(exist_ok=True)
        Path(root, ".claude", "crew.json").write_text(json.dumps(crew))
    return tmp, root


def run_hook(script, event, root, env=None, auto=False):
    full = {k: v for k, v in os.environ.items() if not k.startswith("GUARDRAILS_")}
    full.update({"CLAUDE_PROJECT_DIR": root, "PYTHONDONTWRITEBYTECODE": "1"})
    if auto:
        full["GUARDRAILS_AUTO"] = "1"
    full.update(env or {})
    event = {"cwd": root, "session_id": "t", **event}
    return subprocess.run([sys.executable, str(script)], input=json.dumps(event), capture_output=True,
                          text=True, env=full, cwd=root)


def bash(cmd):
    return {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": cmd}}


def tool(name, **ti):
    return {"hook_event_name": "PreToolUse", "tool_name": name, "tool_input": ti}


def post(name, **ti):
    return {"hook_event_name": "PostToolUse", "tool_name": name, "tool_input": ti, "tool_response": {}}


class HookCase(unittest.TestCase):
    """Lớp cơ sở: mỗi test có một project tạm."""
    branch = "agent/test"
    crew = None

    def setUp(self):
        self._tmp, self.root = make_project(self.branch, self.crew)
        self.addCleanup(self._tmp.cleanup)

    def run_hook(self, script, event, **kw):
        return run_hook(script, event, self.root, **kw)

    def assertBlocked(self, res, msg=""):
        self.assertEqual(res.returncode, 2, f"{msg} phải bị chặn; stdout={res.stdout!r} stderr={res.stderr!r}")

    def assertAllowed(self, res, msg=""):
        self.assertEqual(res.returncode, 0, f"{msg} phải được qua; stderr={res.stderr!r}")

    def write(self, rel, text=""):
        path = Path(self.root, rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path
