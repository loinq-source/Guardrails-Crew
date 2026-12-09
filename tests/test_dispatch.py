"""crew-dispatch: leader giao việc cho nhân viên bằng worktree riêng, đúng quyền vai trò, có trần và kiểm đầu vào."""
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

    def test_member_prompt_lists_same_department_colleagues_only(self):
        self.assertEqual(self.dispatch("run", "backend", "việc").returncode, 0)
        prompt = json.loads(self.log.read_text().splitlines()[0])["argv"][1]
        self.assertIn("crew-dispatch consult", prompt)
        self.assertIn("- qa:", prompt)
        self.assertNotIn("- ba:", prompt)

    def test_consult_asks_colleague_read_only_and_cleans_up(self):
        r = self.dispatch("consult", "qa", "test endpoint này cần phủ gì?", env={"CREW_ROLE": "backend"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Trả lời của qa", r.stdout)
        call = json.loads(self.log.read_text().splitlines()[0])
        self.assertIn("KHÔNG sửa file", call["argv"][1])
        self.assertEqual(call["role"], "qa")
        self.assertEqual(git("branch", "--list", "agent/consult-*", cwd=self.proj).stdout.strip(), "")  # không để lại nhánh

    def test_consult_rejects_other_department_self_leader_and_chains(self):
        for env, role in (({"CREW_ROLE": "backend"}, "ba"), ({"CREW_ROLE": "backend"}, "backend"), ({}, "qa"),
                          ({"CREW_ROLE": "qa", "CREW_CONSULT": "1"}, "backend")):
            r = self.dispatch("consult", role, "câu hỏi", env=env)
            self.assertNotEqual(r.returncode, 0, (env, role))
        self.assertFalse(self.log.exists())

    def test_leader_cannot_run_other_department_member(self):
        r = self.dispatch("run", "backend", "việc", env={"CREW_DEPT": "san-pham"})
        self.assertEqual(r.returncode, 4)
        self.assertIn("ask", r.stderr)
        self.assertFalse(self.log.exists())
        self.assertEqual(self.dispatch("run", "ba", "việc", env={"CREW_DEPT": "san-pham"}).returncode, 0)

    def test_consult_works_for_employee_of_asked_leader(self):
        # leader được nhờ có CREW_DEPTH=1; nhân viên của họ vẫn hỏi được đồng nghiệp
        self.assertEqual(self.dispatch("run", "backend", "việc", env={"CREW_DEPT": "ky-thuat", "CREW_DEPTH": "1"}).returncode, 0)
        call = json.loads(self.log.read_text().splitlines()[0])
        self.assertEqual(call["depth"], "0")

    def test_missing_claude_leaves_no_worktree_or_count(self):
        r = self.dispatch("run", "backend", "việc", env={"CLAUDE_BIN": "khong-co-claude-nay"})
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(git("branch", "--list", "agent/*", cwd=self.proj).stdout.strip(), "")
        self.assertFalse((self.proj / ".claude" / "crew-state").exists())

    def test_member_cannot_ask_other_department(self):
        self.assertEqual(self.dispatch("ask", "san-pham", "gì đó", env={"CREW_ROLE": "backend"}).returncode, 4)

    def test_member_cannot_dispatch_other_members(self):
        r = self.dispatch("run", "qa", "việc", env={"CREW_ROLE": "backend"})
        self.assertEqual(r.returncode, 4)
        self.assertFalse(self.log.exists())

    def test_leader_prompt_describes_redo_then_new_approach(self):
        r = self.dispatch("prompt", "ky-thuat")
        self.assertIn("phương án khác", r.stdout)
        self.assertIn("TỪ ĐẦU", r.stdout)
        self.assertIn("consult", r.stdout)

    def test_runs_member_in_isolated_worktree_with_role_plugin(self):
        r = self.dispatch("run", "backend", "thêm endpoint /health")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        call = json.loads(self.log.read_text().splitlines()[0])
        self.assertEqual(call["auto"], "1")
        self.assertEqual(call["role"], "backend")
        self.assertTrue(call["cwd"].startswith(str(self.work.resolve())) or call["cwd"].startswith(str(self.work)), call["cwd"])
        self.assertEqual(Path(call["project"]).resolve(), Path(call["cwd"]).resolve())
        self.assertIn(str(self.proj / ".claude" / "crew" / "plugins" / "role-backend"), call["argv"])
        self.assertIn("--permission-mode", call["argv"])
        self.assertTrue(any("thêm endpoint /health" in a for a in call["argv"]))
        self.assertIn("Nhánh: agent/backend-", r.stdout)
        self.assertIn("phòng ky-thuat", r.stdout)
        self.assertIn("done.txt", r.stdout)  # leader thấy diff
        self.assertIn("Đã viết xong done.txt", r.stdout)
        branch = [ln for ln in r.stdout.splitlines() if ln.startswith("Nhánh:")][0].split()[1]
        self.assertIn("done.txt", git("show", "--stat", branch, cwd=self.proj).stdout)
        self.assertFalse((self.proj / "done.txt").exists(), "không đụng vào cây làm việc chính")

    def test_member_runs_without_permission_prompts_only_after_risk_accepted(self):
        def mode(env=None):
            r = self.dispatch("run", "backend", "việc", env=env)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            argv = json.loads(self.log.read_text().splitlines()[-1])["argv"]
            return argv[argv.index("--permission-mode") + 1]
        self.assertEqual(mode({"CREW_CONSENT": str(self.work / "khong-co")}), "auto")
        consent = self.work / "accepted"
        consent.write_text("{}")
        self.assertEqual(mode({"CREW_CONSENT": str(consent)}), "bypassPermissions")

    def test_finished_member_must_be_reviewed_by_leader_before_merge_or_pr(self):
        self.env["CREW_DEPT"] = "ky-thuat"
        r = self.dispatch("run", "backend", "thêm endpoint")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        branch = [ln for ln in r.stdout.splitlines() if ln.startswith("Nhánh:")][0].split()[1]
        self.assertIn("crew-dispatch review " + branch, r.stdout)
        self.assertEqual(self.dispatch("pending").stdout.split(), [branch])
        guard = [sys.executable, str(Path(__file__).resolve().parents[1] / "plugins" / "dept-leader" / "hooks" / "scope-guard.py")]
        env = {**self.env, "CREW_DEPT": "ky-thuat", "GUARDRAILS_AUTO": "1", "CLAUDE_PROJECT_DIR": str(self.proj)}

        def hook(cmd):
            ev = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": str(self.proj), "session_id": "t"}
            return subprocess.run(guard, input=json.dumps(ev), capture_output=True, text=True, env=env, cwd=self.proj)
        for cmd in ("git merge --no-ff " + branch, "gh pr create --title x --body y"):
            res = hook(cmd)
            self.assertEqual(res.returncode, 2, cmd)
            self.assertIn("chưa được đánh giá", res.stderr)
        self.assertNotIn("chưa được đánh giá", hook("git merge --abort").stderr)
        stop = [sys.executable, str(Path(__file__).resolve().parents[1] / "plugins" / "dept-leader" / "hooks" / "review-gate.py")]

        def stopping(active=False, auto="1"):
            ev = {"hook_event_name": "Stop", "cwd": str(self.proj), "session_id": "t", "stop_hook_active": active}
            return subprocess.run(stop, input=json.dumps(ev), capture_output=True, text=True, cwd=self.proj,
                                  env={**env, "GUARDRAILS_AUTO": auto})
        self.assertEqual(stopping().returncode, 2)
        self.assertIn(branch, stopping().stderr)
        self.assertEqual(stopping(active=True).returncode, 0)  # đã nhắc một lần thì không kẹt vòng lặp
        self.assertEqual(stopping(auto="0").returncode, 0)
        self.assertEqual(self.dispatch("review", branch, "dat", "ngắn").returncode, 2)  # thiếu đề xuất tối ưu
        self.assertEqual(self.dispatch("review", branch, "tam-duoc", "Đạt, đề xuất thêm index cho cột email").returncode, 2)
        self.assertEqual(self.dispatch("review", "agent/khong-co", "dat", "Đạt, đề xuất thêm index cho cột email").returncode, 2)
        self.assertEqual(self.dispatch("review", branch, "dat", "Đạt; đề xuất: thêm index cho cột email").returncode, 0)
        self.assertEqual(self.dispatch("pending").returncode, 0)
        self.assertEqual(stopping().returncode, 0)
        for cmd in ("git merge --no-ff " + branch, "gh pr create --title x --body y"):
            self.assertNotIn("chưa được đánh giá", hook(cmd).stderr, cmd)
        self.assertEqual(self.dispatch("review", branch, "dat", "Đạt; đề xuất: thêm index cho cột email", env={"CREW_ROLE": "backend"}).returncode, 4)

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

    def test_rejects_bad_role_task_and_missing_install(self):
        for args in (("run", "hacker", "x"), ("run", "dba", "x"), ("run", "../x", "x"), ("run", "backend", ""), ("run", "backend", "x" * 9000), ("run", "backend")):
            with self.subTest(args=args):
                self.assertNotEqual(self.dispatch(*args).returncode, 0)
        self.assertFalse(self.log.exists(), "đầu vào xấu không được chạy claude")

    def test_task_with_shell_metacharacters_is_passed_literally(self):
        evil = 'x"; rm -rf ~ #$(touch /tmp/pwned-by-dispatch)`id`'
        r = self.dispatch("run", "backend", evil)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(any(evil in a for a in json.loads(self.log.read_text().splitlines()[0])["argv"]))
        self.assertFalse(Path("/tmp/pwned-by-dispatch").exists())

    def test_dispatch_cap_per_run(self):
        env = {"CREW_DISPATCH_MAX": "2"}
        self.assertEqual(self.dispatch("run", "backend", "a", env=env).returncode, 0)
        self.assertEqual(self.dispatch("run", "backend", "b", env=env).returncode, 0)
        r = self.dispatch("run", "backend", "c", env=env)
        self.assertEqual(r.returncode, 3)
        self.assertIn("CREW_DISPATCH_MAX", r.stderr)
        self.assertEqual(len(self.log.read_text().splitlines()), 2)

    def test_refuses_when_install_not_committed(self):
        git("rm", "-rq", "--cached", ".claude/crew", cwd=self.proj)
        git("commit", "-qm", "bỏ", cwd=self.proj)
        r = self.dispatch("run", "backend", "x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("chưa commit", r.stderr)
        self.assertEqual(git("branch", "--list", "agent/*", cwd=self.proj).stdout.strip(), "")

    def test_timeout_reports_and_fails(self):
        slow = Path(self._tmp.name) / "slow-claude"
        slow.write_text("#!/bin/sh\nsleep 5\n")
        slow.chmod(0o755)
        r = self.dispatch("run", "backend", "x", env={"CLAUDE_BIN": str(slow), "CREW_TIMEOUT": "1"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("Quá thời gian", r.stdout)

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
        self.assertEqual(self.dispatch("run", "backend", "a", env=env).returncode, 0)
        self.assertEqual(self.dispatch("ask", "san-pham", "b", env=env).returncode, 3)  # ask dùng chung trần với run

    def test_departments_cover_every_role_exactly_once(self):
        d = json.loads((ROOT / "departments.json").read_text())
        members = [m for v in d.values() for m in v["members"]]
        self.assertEqual(len(members), len(set(members)))
        sys.path.insert(0, str(ROOT / "scripts"))
        import crewlib
        self.assertEqual(set(members), set(crewlib.discover_roles()))


if __name__ == "__main__":
    unittest.main()
