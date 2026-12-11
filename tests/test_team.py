import json
import os, subprocess, tempfile, unittest
from pathlib import Path

from monitor.chat import Hub
from monitor.team import Team


def repo():
    d = Path(tempfile.mkdtemp())
    for c in (["init", "-q", "-b", "main"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "i"]):
        subprocess.run(["git", *c], cwd=d, check=True)
    return d


class HubRules(unittest.TestCase):
    def test_only_leader_speaks_to_human(self):
        h = Hub("dev", ["backend", "qa"])
        with self.assertRaises(ValueError):
            h.post("backend", "human", "x")
        h.post("leader", "human", "x", "report")
        with self.assertRaises(ValueError):
            h.post("backend", "ghost", "x")


class TeamFlow(unittest.TestCase):
    def test_report_commits_and_reaches_leader(self):
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        got = []
        t.hub.sink["leader"] = lambda frm, kind, text: got.append((frm, kind, text))
        (t.members["backend"].cwd / "a.txt").write_text("hi")
        self.assertIn("đã gửi", t.tool("backend", "report", {"text": "xong"}))
        self.assertEqual(got[0][:2], ("backend", "report"))
        self.assertIn("a.txt", got[0][2])
        self.assertIn("đã gộp", t.tool("leader", "merge_member", {"role": "backend"}))
        self.assertTrue((t.members["leader"].cwd / "a.txt").exists())
        self.assertIn("chỉ leader", t.tool("backend", "merge_member", {"role": "qa"}))
        t.stop()

    def test_member_stream_becomes_trace_events(self):
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        m = t.members["backend"]
        m._handle({"type": "assistant", "message": {"content": [
            {"type": "thinking", "thinking": "xem file"},
            {"type": "tool_use", "name": "Read", "input": {"file_path": "a.py"}},
            {"type": "text", "text": "xong rồi"}]}})
        m._handle({"type": "user", "message": {"content": [
            {"type": "tool_result", "content": [{"type": "text", "text": "kết quả"}], "is_error": True}]}})
        tr = [e for e in t.hub.events if e["type"] == "trace" and e["role"] == "backend"]
        self.assertEqual([e["kind"] for e in tr], ["thinking", "tool", "text", "result"])
        self.assertEqual(tr[3]["text"], "kết quả")
        self.assertTrue(tr[3]["error"])
        sess = [e for e in t.hub.events if e["type"] == "session" and e["role"] == "backend"]
        self.assertEqual(sess[0]["session"], m.session)
        t.stop()

    def test_language_changes_names_and_prompt_until_work_starts(self):
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        self.assertFalse(t.hub.config["configured"])
        t.configure("en", "Tom")
        self.assertEqual(t.hub.members["leader"]["name"], "Team lead")
        self.assertEqual(t.hub.members["backend"]["name"], t.hub.members["backend"]["title"])
        cmd = t.members["backend"]._command()
        prompt = cmd[cmd.index("--append-system-prompt") + 1]
        self.assertIn("English", prompt)
        self.assertIn('"Tom"', prompt)
        with self.assertRaises(ValueError):
            t.configure("xx", "")
        t.members["leader"].proc = object()  # đã chạy
        with self.assertRaises(ValueError):
            t.configure("ja", "")
        t.members["leader"].proc = None
        t.stop()

    def test_team_settings_switch_off_skill_and_guard_blocks_it(self):
        from monitor import settings
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        skill = next(i for i in settings.skills_of("backend"))["name"]
        self.assertIsNone(settings.blocked(t.settings_path, "backend", "Skill", {"skill": "cc-backend:" + skill}))
        t.change_settings({"role": "backend", "id": "skill:" + skill, "on": False})
        self.assertIn(skill, settings.blocked(t.settings_path, "backend", "Skill", {"skill": "cc-backend:" + skill}))
        self.assertIsNone(settings.blocked(t.settings_path, "qa", "Skill", {"skill": skill}))
        t.change_settings({"role": "backend", "id": "web:WebFetch", "on": False})
        self.assertIsNotNone(settings.blocked(t.settings_path, "backend", "WebFetch", {}))
        with self.assertRaises(ValueError):
            t.change_settings({"role": "backend", "id": "skill:khong-co", "on": False})
        cfg = json.loads(t.members["backend"]._settings().read_text())
        cmds = [h["command"] for m in cfg["hooks"]["PreToolUse"] for h in m["hooks"]]
        self.assertTrue(any("monitor.guard" in c for c in cmds))
        self.assertTrue(any(c.startswith("python3 ") and "scope_guard.py" in c for c in cmds))
        t.change_settings({"reset": True})
        self.assertIsNone(settings.blocked(t.settings_path, "backend", "WebFetch", {}))
        t.stop()

    def test_coordinator_grants_minimal_write_scope_and_rejects_protected(self):
        import importlib.util, os
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        self.assertIn("chỉ coordinator", t.tool("backend", "grant_access", {"role": "frontend", "path": "x/**", "reason": "r"}))
        for bad in ("**", "/etc/passwd", "../x/**", ".git/hooks/**", ".env", "a/secrets/**", "~/x"):
            self.assertIn("bị từ chối", t.tool("coordinator", "grant_access", {"role": "frontend", "path": bad, "reason": "r"}), bad)
        self.assertIn("lý do", t.tool("coordinator", "grant_access", {"role": "frontend", "path": "infra/web/**", "reason": ""}))
        wt = t.members["frontend"].cwd
        out = t.tool("coordinator", "grant_access", {"role": "frontend", "path": f"{wt}/infra/web/**", "reason": "sửa giao diện"})
        self.assertIn("đề xuất #1", out)
        self.assertEqual(t.grant_list(), [])  # chưa duyệt thì chưa có quyền
        t.members["frontend"].deliver = lambda *a: None
        self.assertIn("hỏi người dùng", t.tool("leader", "approve_access", {"id": 1}))
        t.hub.post("leader", "human", "Anh cho frontend ghi crewhub/web nhé?", "report")
        self.assertIn("hỏi người dùng", t.tool("leader", "approve_access", {"id": 1}))  # chưa được trả lời
        self.assertIn("chỉ leader", t.tool("backend", "approve_access", {"id": 1}))
        t.hub.post("human", "leader", "ok đồng ý", "human")
        self.assertIn("đồng ý", t.tool("leader", "approve_access", {"id": 1}))
        self.assertEqual(t.grant_list()[0]["glob"], "infra/web/**")
        spec = importlib.util.spec_from_file_location("guardlib", Path(__file__).resolve().parent.parent / ".claude/hooks/guardlib.py")
        g = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(g)
        os.environ.update(CREW_GRANTS_FILE=str(t.grants_path), CREW_ROLE="frontend")
        try:
            self.assertIn("infra/web/**", g.apply_grants({"role": "frontend", "write": ["frontend/**"]})["write"])
            os.environ["CREW_ROLE"] = "qa"
            self.assertEqual(g.apply_grants({"role": "qa", "write": ["tests/**"]})["write"], ["tests/**"])
        finally:
            os.environ.pop("CREW_GRANTS_FILE"), os.environ.pop("CREW_ROLE")
        self.assertIn("đã gỡ", t.tool("coordinator", "revoke_access", {"role": "frontend", "path": "infra/web/**"}))
        self.assertEqual(t.grant_list(), [])
        t.stop()

    def test_leader_cannot_approve_without_asking_but_human_can_and_deny_works(self):
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        for m in t.members.values():
            m.deliver = lambda *a: None
        wt = t.members["frontend"].cwd
        t.tool("coordinator", "grant_access", {"role": "frontend", "path": f"{wt}/infra/a/**", "reason": "r"})
        t.tool("coordinator", "grant_access", {"role": "frontend", "path": f"{wt}/infra/b/**", "reason": "r"})
        self.assertIn("đang chờ", t.tool("coordinator", "grant_access", {"role": "frontend", "path": f"{wt}/infra/b/**", "reason": "r"}))
        self.assertIn("chưa được duyệt", t.tool("leader", "approve_access", {"id": 1}))
        self.assertIn("từ chối", t.tool("leader", "deny_access", {"id": 1, "reason": "không cần"}))
        self.assertEqual(t.grant_list(), [])
        self.assertIn("đồng ý", t.decide(2, True, "human"))
        self.assertEqual([g["glob"] for g in t.grant_list()], ["infra/b/**"])
        self.assertIn("đã", t.tool("leader", "approve_access", {"id": 2}))
        t.stop()

    def test_leader_sets_model_per_member_and_sees_workload(self):
        t = Team(repo(), "dev", "http://127.0.0.1:1", model="sonnet", claude_bin="true")
        for r, m in t.members.items():
            m.deliver = t.hub.sink[r] = lambda *a: None
        be = t.members["backend"]
        self.assertEqual(t.hub.members["backend"]["model"], "sonnet")
        self.assertIn("chỉ leader", t.tool("backend", "set_model", {"role": "qa", "model": "haiku"}))
        self.assertIn("không hợp lệ", t.tool("leader", "set_model", {"role": "backend", "model": "gpt"}))
        self.assertIn("không đổi", t.tool("leader", "set_model", {"role": "leader", "model": "haiku"}))
        out = t.tool("leader", "send_message", {"to": "backend", "text": "sửa chính tả README", "model": "haiku"})
        self.assertIn("model haiku", out)
        self.assertIn("backend 1", out)
        self.assertIn("Ít việc nhất", out)
        self.assertEqual((be.model, be.model_dirty, t.hub.members["backend"]["model"]), ("haiku", True, "haiku"))
        self.assertTrue(any(e["type"] == "status" and e["role"] == "backend" and e.get("model") == "haiku" for e in t.hub.events))
        cmd = be._command()
        self.assertEqual(cmd[cmd.index("--model") + 1], "haiku")
        self.assertIn("--session-id", cmd)
        be.has_session = True
        self.assertIn("--resume", be._command())
        self.assertIn("haiku", t.tool("leader", "list_team", {}))
        self.assertIn("mặc định", t.tool("leader", "set_model", {"role": "backend", "model": "default"}))
        t.stop()

    def test_idle_team_without_finish_nudges_leader_then_gives_up(self):
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        got = []
        t.members["leader"].deliver = t.hub.sink["leader"] = lambda frm, kind, text: got.append(text)
        t.say("làm X")
        t._after_quiet()
        self.assertIn("CHƯA báo kết quả", got[-1])
        t.tool("leader", "send_message", {"to": "human", "text": "anh chọn A hay B?", "needs_reply": "true"})
        n = len(got)
        t._after_quiet()  # đang chờ người dùng trả lời: không nhắc
        self.assertEqual(len(got), n)
        t.say("chọn A")  # là câu trả lời, không phải yêu cầu mới
        self.assertEqual(t.queue, [])
        for _ in range(Team.NUDGE_MAX + 1):
            t._after_quiet()
        self.assertIsNone(t.open_task)
        self.assertTrue(any(e["type"] == "message" and e["frm"] == "hệ thống" for e in t.hub.events))
        t.stop()

    def test_safe_grant_is_auto_approved_but_dangerous_waits_for_user(self):
        from monitor import grants
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        for m in t.members.values():
            m.deliver = lambda *a: None
        wt = t.members["frontend"].cwd
        out = t.tool("coordinator", "grant_access", {"role": "frontend", "path": f"{wt}/site/**", "reason": "dựng trang tĩnh"})
        self.assertIn("tự duyệt", out)
        self.assertEqual([g["glob"] for g in t.grant_list()], ["site/**"])
        for path, why in (("docs/**", "xoá file cũ trong docs"), ("docs/**", "đọc token để gọi API"), (".github/workflows/**", "sửa CI"),
                          ("infra/x/**", "sửa"), ("config/**", "cần đọc mật khẩu"), ("*.json", "sửa")):
            self.assertTrue(grants.risk(path, why), (path, why))
        self.assertEqual(grants.risk("site/**", "dựng trang tĩnh"), "")
        out = t.tool("coordinator", "grant_access", {"role": "frontend", "path": "docs/**", "reason": "xoá file cũ"})
        self.assertIn("nguy hiểm", out)
        self.assertEqual([g["glob"] for g in t.grant_list()], ["site/**"])
        self.assertIn("hỏi người dùng", t.tool("leader", "approve_access", {"id": 2}))
        t.stop()

    def test_team_memory_survives_runs_and_reaches_leader_prompt(self):
        from monitor import memory, prompts
        proj = repo()
        t = Team(proj, "dev", "http://127.0.0.1:1", claude_bin="true")
        t.members["leader"].deliver = lambda *a: None
        t.say("làm trang đăng nhập")
        t.tool("leader", "send_message", {"to": "human", "text": "Xong trang đăng nhập"})
        self.assertIn("chỉ leader", t.tool("backend", "remember", {"text": "x"}))
        self.assertIn("đã ghi", t.tool("leader", "remember", {"text": "còn thiếu quên mật khẩu"}))
        t.stop()
        text = memory.read(proj)
        for part in ("làm trang đăng nhập", "Xong trang đăng nhập", "quên mật khẩu"):
            self.assertIn(part, text)
        t2 = Team(proj, "dev", "http://127.0.0.1:1", claude_bin="true")
        self.assertIn("quên mật khẩu", prompts.build("leader", "Leader", "b", "r", [], "vi", "", memory.read(proj)))
        self.assertIn("Bộ nhớ của đội đang trống", prompts.build("leader", "Leader", "b", "r", [], "vi", "", ""))
        t2.stop()

    def test_scope_block_is_forwarded_to_coordinator_once(self):
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        got = []
        t.members["coordinator"].deliver = lambda frm, kind, text: got.append((frm, text))
        t.hub.blocked("frontend", "PreToolUse:Write", "role frontend: ghi ngoài scope bị cấm: a.html")
        t.hub.blocked("frontend", "PreToolUse:Write", "role frontend: ghi ngoài scope bị cấm: a.html")
        t.hub.blocked("frontend", "PreToolUse:Bash", "đường dẫn nằm ngoài project: ../x")
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0][0], "frontend")
        t.stop()

    def test_leader_bypasses_permissions_but_cannot_read_secrets(self):
        import subprocess, sys
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true", isolate=False)
        lead, other = t.members["leader"]._command(), t.members["backend"]._command()
        self.assertEqual(lead[lead.index("--permission-mode") + 1], "bypassPermissions")
        self.assertEqual(other[other.index("--permission-mode") + 1], "acceptEdits")
        cfg = json.loads(t.members["leader"]._settings().read_text())
        cmds = [h["command"] for m in cfg["hooks"]["PreToolUse"] for h in m["hooks"]]
        self.assertTrue(any("sensitive_read_block.py" in c for c in cmds))
        self.assertFalse(any("scope_guard.py" in c for c in cmds))
        self.assertIn("Read(**/.env)", cfg["permissions"]["deny"])
        hook = Path(__file__).resolve().parent.parent / ".claude/hooks/sensitive_read_block.py"
        def run(tool, inp):
            ev = json.dumps({"tool_name": tool, "tool_input": inp, "cwd": str(t.project), "session_id": "s"})
            return subprocess.run([sys.executable, str(hook)], input=ev, text=True, capture_output=True,
                                  env={**os.environ, "CLAUDE_PROJECT_DIR": str(t.project), "GUARDRAILS_STATE_DIR": str(t.state / "g")}).returncode
        self.assertEqual(run("Bash", {"command": "cat .env"}), 2)
        self.assertEqual(run("Read", {"file_path": str(t.project / ".env")}), 2)
        self.assertEqual(run("Bash", {"command": "ls -la"}), 0)
        t.stop()

    def test_rm_only_temp_test_files_without_approval(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("guardlib3", Path(__file__).resolve().parent.parent / ".claude/hooks/guardlib.py")
        g = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(g)
        d = str(repo())
        for ok in ("rm tmp/a.py", "rm tmp_test_x.py", "rm -f .pytest_cache/x", "rm out.tmp", "rm backend/tests/__pycache__/a.pyc"):
            self.assertIsNone(g.command_problem(ok, d), ok)
        for bad in ("rm src/app.py", "rm README.md", "rm -rf tmp"):
            self.assertIsNotNone(g.command_problem(bad, d), bad)
        from monitor import grants
        self.assertEqual(grants.risk("backend/tests/**", "xoá file test tạm thời"), "")
        self.assertTrue(grants.risk("backend/**", "xoá file"))
        self.assertTrue(grants.risk("backend/tests/**", "xoá file tmp và đọc token"))

    def test_shared_hooks_fit_the_hub_workflow(self):
        import importlib.util, os
        spec = importlib.util.spec_from_file_location("guardlib2", Path(__file__).resolve().parent.parent / ".claude/hooks/guardlib.py")
        g = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(g)
        d = repo()
        (d / "x.txt").write_text("hi")
        self.assertEqual(g.pending_work(str(d))[0], "dirty")  # ngoài Crew Hub vẫn bắt commit trước khi dừng
        os.environ["CREW_HUB"] = "1"
        try:
            self.assertIsNone(g.pending_work(str(d)))  # trong Crew Hub, hub tự commit khi báo cáo
        finally:
            os.environ.pop("CREW_HUB")
        code, _ = g.run_tool(["sh", "-c", "echo 'npm error npx canceled due to missing packages' >&2; exit 1"], str(d))
        self.assertEqual(code, 0)  # công cụ lint chưa cài không phải lỗi của code
        code, _ = g.run_tool(["sh", "-c", "echo real failure; exit 1"], str(d))
        self.assertEqual(code, 1)

    def test_new_request_waits_for_current_work_then_goes_to_leader(self):
        import time
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        got = []
        t.members["leader"].deliver = t.hub.sink["leader"] = lambda frm, kind, text, **kw: got.append((frm, kind, text))
        t.say("việc đầu")  # đội rảnh: đi thẳng
        self.assertEqual(got[-1][:2], ("human", "human"))
        t.members["backend"].busy = True  # đang làm việc cũ
        t.say("việc mới")
        self.assertEqual(t.queue, ["việc mới"])
        self.assertEqual(got[-1][0], "hệ thống")
        self.assertIn("KHÔNG bắt đầu", got[-1][2])
        self.assertTrue(any(e["type"] == "queue" and e["count"] == 1 for e in t.hub.events))
        n = len(got)
        t._release_next()  # vẫn bận
        self.assertEqual(len(got), n)
        t.members["backend"].busy = False
        t._release_next()  # đội rảnh nhưng leader chưa báo kết quả: việc cũ chưa đóng
        self.assertEqual(t.queue, ["việc mới"])
        self.assertIn("evidence", t.tool("leader", "finish_task", {"result": "success", "summary": "xong"}))
        self.assertIn("audit", t.tool("leader", "finish_task", {"result": "success", "summary": "xong", "evidence": "pytest 5 passed"}))
        self.assertIn("tried", t.tool("leader", "finish_task", {"result": "partial", "summary": "dở"}))
        self.assertIn("chỉ leader", t.tool("backend", "finish_task", {"result": "success", "summary": "x", "evidence": "y"}))
        t.members["backend"].busy = True
        self.assertIn("còn đang làm", t.tool("leader", "finish_task", {"result": "success", "summary": "x", "evidence": "y"}))
        t.members["backend"].busy = False
        self.assertIn("đã báo", t.tool("leader", "finish_task", {"result": "success", "summary": "xong", "evidence": "pytest 5 passed", "audit": "mục 1 xong ở a.py"}))
        self.assertTrue(any(e["type"] == "message" and e["to"] == "human" and "Hoàn thành 100%" in e["text"] and "pytest 5 passed" in e["text"] for e in t.hub.events))
        t._release_next()
        self.assertEqual(t.queue, [])
        self.assertEqual(got[-1][:2], ("human", "human"))
        self.assertIn("việc mới", got[-1][2])
        t.members["backend"].busy = True
        t.say("khẩn")
        t.release_now()
        self.assertEqual(got[-1][2], "khẩn")
        t.members["backend"].busy = False
        t.stop()

    def test_leader_checks_feasibility_then_coordinator_plans(self):
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        def prompt(role):
            cmd = t.members[role]._command()
            return cmd[cmd.index("--append-system-prompt") + 1]
        lead = prompt("leader")
        self.assertIn("làm được yêu cầu này không", lead)
        self.assertIn('"coordinator"', lead)
        coord = prompt("coordinator")
        self.assertIn("PHÂN BỔ VIỆC", coord)
        self.assertIn('send_message(to="leader")', coord)
        self.assertIn("KHÔNG giao việc cho nhân viên", coord)
        t.stop()

    def test_restart_flag_stops_the_running_team(self):
        import json, os, signal, subprocess, sys, time
        from monitor import __main__ as cli
        d = repo()
        (d / ".crewhub").mkdir()
        p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        (d / ".crewhub" / "server.json").write_text(json.dumps({"pid": p.pid, "url": "http://127.0.0.1:1"}))
        cli.alive = lambda project: None if p.poll() is not None else "up"
        cli.stop_running(d)
        self.assertIsNotNone(p.poll())


if __name__ == "__main__":
    unittest.main()


class PreemptHuman(unittest.TestCase):
    def test_human_message_interrupts_busy_member(self):
        import io
        from monitor.member import Member, RESUME_NOTE

        class Proc:
            stdin = io.StringIO()
            def poll(self): return None

        m = Member.__new__(Member)
        m.lock, m.pending, m.busy, m.reported, m.proc = __import__("threading").RLock(), [], True, False, Proc()
        m._pump = lambda: None
        m.deliver("human", "human", "lâu thế e")
        sent = m.proc.stdin.getvalue()
        self.assertIn('"subtype": "interrupt"', sent)
        self.assertEqual(m.pending[-1], RESUME_NOTE)
        m.proc.stdin = io.StringIO()
        m.deliver("dev", "report", "xong")  # tin của đồng đội không ngắt lượt
        self.assertEqual(m.proc.stdin.getvalue(), "")


class ModelRouting(unittest.TestCase):
    def test_task_waits_for_coordinator_model_then_is_delivered(self):
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        t.HOLD_SECS = 60
        coord, got = [], []
        t.members["coordinator"].deliver = lambda frm, kind, text, **kw: coord.append(text)
        dev = next(r for r in t.members if r not in ("leader", "coordinator"))
        t.hub.sink[dev] = lambda frm, kind, text: got.append(text)
        t.tool("leader", "send_message", {"to": dev, "text": "đọc file README"})
        self.assertTrue(coord and "[Chọn model]" in coord[0])
        self.assertEqual(got, [])  # chưa giao: chờ coordinator chọn model
        self.assertIn("đã đặt model haiku", t.tool("coordinator", "set_model", {"role": dev, "model": "haiku"}))
        self.assertEqual(got, ["đọc file README"])
        self.assertEqual(t.members[dev].model, "haiku")
        self.assertIn("chỉ leader và coordinator", t.tool(dev, "set_model", {"role": dev, "model": "opus"}))

    def test_leader_chosen_model_skips_routing(self):
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        coord, got = [], []
        t.members["coordinator"].deliver = lambda frm, kind, text, **kw: coord.append(text)
        dev = next(r for r in t.members if r not in ("leader", "coordinator"))
        t.hub.sink[dev] = lambda frm, kind, text: got.append(text)
        t.tool("leader", "send_message", {"to": dev, "text": "làm gì đó", "model": "sonnet"})
        self.assertEqual((coord, got), ([], ["làm gì đó"]))


class SessionResume(unittest.TestCase):
    def test_resume_only_when_session_was_saved(self):
        from monitor.member import Member
        m = Member.__new__(Member)
        m.session, m.has_session = "no-such-session-id", True
        m._start = Member._start.__get__(m)
        # chưa có file phiên: không được dùng --resume
        self.assertFalse(m._session_saved())
        try:
            m._start()
        except Exception:
            pass  # không có hub/tiến trình thật; chỉ cần cờ được hạ xuống trước khi khởi động
        self.assertFalse(m.has_session)
