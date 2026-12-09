"""Leader điều phối nhân viên là sub-agent: hook agent-gate, quyền theo vai trò, đánh giá bắt buộc, MCP gộp; crew-dispatch ask/review/pending."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DISPATCH = ROOT / "scripts" / "crew-dispatch"


def git(*args, cwd):
    return subprocess.run(["git", "-c", "user.email=t@example.com", "-c", "user.name=t", *args], cwd=cwd, check=True, capture_output=True, text=True)


class DispatchTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        base = Path(self._tmp.name)
        self.proj, self.work = base / "proj", base / "work"
        self.proj.mkdir()
        git("init", "-q", "-b", "main", cwd=self.proj)
        crew = self.proj / ".claude" / "crew"
        for r in ("backend", "qa", "ba", "dept-leader"):
            d = crew / "plugins" / (r if r == "dept-leader" else f"role-{r}")
            (d / ".claude-plugin").mkdir(parents=True)
            (d / "settings.json").write_text("{}")
            (d / ".claude-plugin" / "plugin.json").write_text(json.dumps({"description": f"mô tả {r}"}))
        (crew / "VERSION").write_text("1.0.0\n")
        (crew / "departments.json").write_text((ROOT / "departments.json").read_text())
        (self.proj / ".claude" / "crew.lock.json").write_text(json.dumps({"version": "1.0.0", "roles": ["backend", "qa", "ba"]}))
        (self.proj / "a.txt").write_text("x\n")
        git("add", "-A", cwd=self.proj)
        git("commit", "-qm", "init", cwd=self.proj)
        self.log = base / "claude.log"
        fake = base / "fake-claude"
        fake.write_text(f"""#!/usr/bin/env python3
import json, os, subprocess, sys
open({str(self.log)!r}, "a").write(json.dumps({{"argv": sys.argv[1:], "cwd": os.getcwd(), "auto": os.environ.get("GUARDRAILS_AUTO"),
    "project": os.environ.get("CLAUDE_PROJECT_DIR"), "role": os.environ.get("CREW_ROLE"), "depth": os.environ.get("CREW_DEPTH")}}) + "\\n")
open("done.txt", "w").write("ok\\n")
subprocess.run(["git", "add", "-A"]); subprocess.run(["git", "-c", "user.email=a@b.c", "-c", "user.name=a", "commit", "-qm", "viec"])
print("Đã viết xong done.txt")
""")
        fake.chmod(0o755)
        self.env = {**os.environ, "CREW_ROOT": str(self.proj), "CREW_WORK_DIR": str(self.work), "CLAUDE_BIN": str(fake), "CREW_RUN": "t1"}

    def tearDown(self):
        self._tmp.cleanup()

    def dispatch(self, *args, env=None):
        return subprocess.run([sys.executable, str(DISPATCH), *args], cwd=self.proj, capture_output=True, text=True, env={**self.env, **(env or {})})







    def test_member_cannot_ask_other_department(self):
        self.assertEqual(self.dispatch("ask", "san-pham", "gì đó", env={"CREW_ROLE": "backend"}).returncode, 4)



    def test_leader_and_every_role_ship_the_review_and_handover_skills(self):
        plugins = Path(__file__).resolve().parents[1] / "plugins"
        for name in ("assign-work", "evaluate-staff-work", "retry-with-new-approach", "open-pull-request"):
            text = (plugins / "dept-leader" / "skills" / name / "SKILL.md").read_text()
            self.assertIn(f"name: {name}", text)
        self.assertIn("crew-dispatch review", (plugins / "dept-leader" / "skills" / "evaluate-staff-work" / "SKILL.md").read_text())
        roles = sorted(p for p in plugins.glob("role-*"))
        self.assertGreaterEqual(len(roles), 14)
        for role in roles:
            self.assertIn("ĐỀ XUẤT TỐI ƯU", (role / "skills" / "handover-to-leader" / "SKILL.md").read_text(), role.name)
        self.assertIn("review-gate", (plugins / "dept-leader" / "hooks" / "hooks.json").read_text())






    def test_departments_listed_and_prompt_names_members_and_rules(self):
        r = self.dispatch("prompt", "ky-thuat")
        self.assertEqual(r.returncode, 0, r.stderr)
        for want in ("TRƯỞNG PHÒNG Kỹ thuật", "- backend: mô tả backend", "- qa: mô tả qa", "- san-pham (Sản phẩm)",
                     "KHÔNG merge PR", "agent/ky-thuat-"):
            self.assertIn(want, r.stdout)
        self.assertNotIn("- ba:", r.stdout)  # ba thuộc phòng khác
        self.assertEqual(self.dispatch("prompt", "du-lieu").returncode, 2, "phòng chưa cài nhân viên nào thì không có")
        self.assertEqual(self.dispatch("prompt", "x;y").returncode, 2)

    def test_choose_menu_lists_only_departments_with_installed_staff(self):
        r = subprocess.run([sys.executable, str(DISPATCH), "choose"], cwd=self.proj, input="2\n", capture_output=True, text=True, env=self.env)
        self.assertEqual(r.stdout.strip(), "san-pham")
        self.assertIn("Kỹ thuật", r.stderr)
        self.assertNotIn("Dữ liệu", r.stderr)
        bad = subprocess.run([sys.executable, str(DISPATCH), "choose"], cwd=self.proj, input="9\n", capture_output=True, text=True, env=self.env)
        self.assertNotEqual(bad.returncode, 0)

    def test_ask_runs_other_leader_with_depth_and_dept_env(self):
        r = self.dispatch("ask", "san-pham", "viết đặc tả cho trang đăng nhập", env={"CREW_DEPT": "ky-thuat"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        call = json.loads(self.log.read_text().splitlines()[0])
        self.assertIn(str(self.proj / ".claude" / "crew" / "plugins" / "dept-leader"), call["argv"])
        prompt = [a for a in call["argv"] if "TRƯỞNG PHÒNG" in a][0]
        self.assertIn("TRƯỞNG PHÒNG Sản phẩm", prompt)
        self.assertIn("YÊU CẦU TỪ TRƯỞNG PHÒNG ky-thuat", prompt)
        self.assertIn("viết đặc tả cho trang đăng nhập", prompt)
        self.assertIn("KHÔNG mở Pull Request", prompt)
        self.assertIn("trưởng phòng san-pham", r.stdout)

    def test_ask_refuses_chain_self_unknown_and_shares_cap(self):
        self.assertEqual(self.dispatch("ask", "san-pham", "x", env={"CREW_DEPTH": "1"}).returncode, 4)
        self.assertNotEqual(self.dispatch("ask", "ky-thuat", "x", env={"CREW_DEPT": "ky-thuat"}).returncode, 0)
        self.assertNotEqual(self.dispatch("ask", "du-lieu", "x").returncode, 0)
        self.assertNotEqual(self.dispatch("ask", "san-pham", "").returncode, 0)
        self.assertFalse(self.log.exists())
        env = {"CREW_DISPATCH_MAX": "1"}
        self.assertEqual(self.dispatch("ask", "san-pham", "a", env=env).returncode, 0)
        self.assertEqual(self.dispatch("ask", "san-pham", "b", env=env).returncode, 3)  # trần số lần giao việc mỗi lần chạy

    # ---- nhân viên là sub-agent của leader
    PLUGIN = ROOT / "plugins" / "dept-leader"

    def hook(self, script, event, env=None):
        full = {**self.env, "CREW_DEPT": "ky-thuat", "GUARDRAILS_AUTO": "1", "CLAUDE_PROJECT_DIR": str(self.proj), **(env or {})}
        ev = {"cwd": str(self.proj), "session_id": "t", **event}
        return subprocess.run([sys.executable, str(self.PLUGIN / "hooks" / script)], input=json.dumps(ev), capture_output=True,
                              text=True, env=full, cwd=self.proj)

    def agent_call(self, event="PreToolUse", role="backend", **extra):
        return {"hook_event_name": event, "tool_name": "Agent", "tool_input": {"subagent_type": f"dept-leader:{role}", "description": "thêm endpoint"}, **extra}

    def test_leader_prompt_uses_subagents_and_describes_redo_then_new_approach(self):
        out = self.dispatch("prompt", "ky-thuat").stdout
        for want in ("công cụ Agent", "tiền tố `dept-leader:`", "SendMessage", "phương án khác", "TỪ ĐẦU", "crew-dispatch review", "DUY NHẤT nói chuyện với người dùng"):
            self.assertIn(want, out)
        for gone in ("crew-dispatch run", "crew-dispatch consult"):
            self.assertNotIn(gone, out)

    def test_agent_gate_allows_only_own_department_members(self):
        self.assertEqual(self.hook("agent-gate.py", self.agent_call(role="backend")).returncode, 0)
        self.assertEqual(self.hook("agent-gate.py", self.agent_call(role="qa")).returncode, 0)
        other = self.hook("agent-gate.py", self.agent_call(role="ba"))
        self.assertEqual(other.returncode, 2)
        self.assertIn("crew-dispatch ask", other.stderr)
        self.assertEqual(self.hook("agent-gate.py", self.agent_call(role="dba")).returncode, 2)  # chưa cài
        self.assertEqual(self.hook("agent-gate.py", self.agent_call(role="Explore")).returncode, 0)
        nested = self.hook("agent-gate.py", self.agent_call(role="qa", agent_id="a1", agent_type="dept-leader:backend"))
        self.assertEqual(nested.returncode, 2)  # nhân viên không giao việc tiếp

    def test_agent_gate_caps_dispatches_per_run(self):
        env = {"CREW_DISPATCH_MAX": "2"}
        for _ in range(2):
            self.assertEqual(self.hook("agent-gate.py", self.agent_call(), env=env).returncode, 0)
        capped = self.hook("agent-gate.py", self.agent_call(), env=env)
        self.assertEqual(capped.returncode, 2)
        self.assertIn("CREW_DISPATCH_MAX", capped.stderr)

    def test_subagent_scope_follows_its_role_and_leader_stays_read_only(self):
        def write(path, **extra):
            ev = {"hook_event_name": "PreToolUse", "tool_name": "Write", "tool_input": {"file_path": str(self.proj / path)}, **extra}
            return self.hook("scope-guard.py", ev).returncode
        self.assertEqual(write("backend/api.py", agent_id="a1", agent_type="dept-leader:backend"), 0)
        self.assertEqual(write("frontend/app.js", agent_id="a1", agent_type="dept-leader:backend"), 2)
        self.assertEqual(write("frontend/app.js", agent_id="a2", agent_type="dept-leader:frontend"), 0)
        self.assertEqual(write("backend/api.py"), 2)  # leader tự sửa code: bị chặn
        self.assertEqual(write("BOARD.md"), 0)

    def test_finished_member_must_be_reviewed_before_merge_pr_or_stop(self):
        done = self.hook("agent-gate.py", self.agent_call(event="PostToolUse"))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("crew-dispatch review backend-1", done.stdout)
        self.assertEqual(self.dispatch("pending", env={"CREW_DEPT": "ky-thuat"}).stdout.split(), ["backend-1"])

        def bash(cmd):
            return self.hook("scope-guard.py", {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": cmd}})

        def stopping(active=False, auto="1"):
            return self.hook("review-gate.py", {"hook_event_name": "Stop", "stop_hook_active": active}, env={"GUARDRAILS_AUTO": auto})
        for cmd in ("git merge --no-ff agent/x", "gh pr create --title x --body y"):
            res = bash(cmd)
            self.assertEqual(res.returncode, 2, cmd)
            self.assertIn("chưa được đánh giá", res.stderr)
        self.assertNotIn("chưa được đánh giá", bash("git merge --abort").stderr)
        self.assertEqual(stopping().returncode, 2)
        self.assertIn("backend-1", stopping().stderr)
        self.assertEqual(stopping(active=True).returncode, 0)  # đã nhắc một lần thì không kẹt vòng lặp
        self.assertEqual(stopping(auto="0").returncode, 0)
        rv = lambda *a, env=None: self.dispatch("review", *a, env={"CREW_DEPT": "ky-thuat", **(env or {})})
        self.assertEqual(rv("backend-1", "dat", "ngắn").returncode, 2)  # thiếu đề xuất tối ưu
        self.assertEqual(rv("backend-1", "tam-duoc", "Đạt, đề xuất thêm index cho cột email").returncode, 2)
        self.assertEqual(rv("qa-9", "dat", "Đạt, đề xuất thêm index cho cột email").returncode, 2)
        self.assertEqual(rv("backend-1", "dat", "Đạt; đề xuất: thêm index cho cột email", env={"CREW_ROLE": "backend"}).returncode, 4)
        self.assertEqual(rv("backend-1", "dat", "Đạt; đề xuất: thêm index cho cột email").returncode, 0)
        self.assertEqual(stopping().returncode, 0)
        for cmd in ("git merge --no-ff agent/x", "gh pr create --title x --body y"):
            self.assertNotIn("chưa được đánh giá", bash(cmd).stderr, cmd)
        second = self.hook("agent-gate.py", self.agent_call(event="PostToolUse"))
        self.assertIn("backend-2", second.stdout)

    def test_mcp_config_merges_member_servers(self):
        qa = self.proj / ".claude" / "crew" / "plugins" / "role-qa"
        (qa / ".mcp.json").write_text(json.dumps({"mcpServers": {"playwright": {"command": "npx", "args": ["x"]}}}))
        got = json.loads(self.dispatch("mcp", "ky-thuat").stdout)
        self.assertEqual(list(got["mcpServers"]), ["playwright"])
        self.assertEqual(json.loads(self.dispatch("mcp", "san-pham").stdout), {"mcpServers": {}})
        self.assertNotEqual(self.dispatch("mcp", "x;y").returncode, 0)

    def test_asked_leader_runs_without_prompts_only_after_risk_accepted(self):
        def mode(env):
            self.assertEqual(self.dispatch("ask", "san-pham", "việc", env=env).returncode, 0)
            argv = json.loads(self.log.read_text().splitlines()[-1])["argv"]
            return argv[argv.index("--permission-mode") + 1]
        self.assertEqual(mode({"CREW_CONSENT": str(self.work / "khong-co")}), "auto")
        consent = self.work / "accepted"
        consent.parent.mkdir(parents=True, exist_ok=True)
        consent.write_text("{}")
        self.assertEqual(mode({"CREW_CONSENT": str(consent)}), "bypassPermissions")

    def test_missing_claude_leaves_no_worktree_or_count(self):
        r = self.dispatch("ask", "san-pham", "việc", env={"CLAUDE_BIN": "khong-co-claude-nay"})
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(git("branch", "--list", "agent/*", cwd=self.proj).stdout.strip(), "")
        self.assertFalse((self.proj / ".claude" / "crew-state").exists())

    def test_every_role_has_a_subagent_definition_and_scope_in_the_leader_plugin(self):
        d = json.loads((ROOT / "departments.json").read_text())
        for m in [m for v in d.values() for m in v["members"]]:
            text = (self.PLUGIN / "agents" / f"{m}.md").read_text()
            self.assertIn(f"name: {m}", text)
            self.assertIn("disallowedTools: Agent", text)
            self.assertIn("ĐỀ XUẤT TỐI ƯU", text)
            self.assertEqual(json.loads((self.PLUGIN / "roles" / f"{m}.json").read_text())["role"], m)

    def test_departments_cover_every_role_exactly_once(self):
        d = json.loads((ROOT / "departments.json").read_text())
        members = [m for v in d.values() for m in v["members"]]
        self.assertEqual(len(members), len(set(members)))
        sys.path.insert(0, str(ROOT / "scripts"))
        import crewlib
        self.assertEqual(set(members), set(crewlib.discover_roles()))


if __name__ == "__main__":
    unittest.main()
