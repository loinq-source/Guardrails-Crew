"""Một thành viên = một tiến trình `claude` chạy lâu dài trong worktree riêng, nhận từng lượt qua stdin (stream-json)."""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import threading
import uuid
from pathlib import Path

from . import memory, prompts, roles, settings, worktree
from .chat import LEADER, Hub

def short(tool: str, inp: dict) -> str:
    arg = inp.get("file_path") or inp.get("command") or inp.get("pattern") or inp.get("path") or inp.get("to") or ""
    arg = str(arg).replace("\n", " ")
    return f"{tool} {arg[:60]}".strip()


RESUME_NOTE = ("[Hệ thống] Lượt làm việc trước của bạn vừa bị tạm dừng để bạn trả lời người dùng. Trả lời ngay bằng send_message(to=human), "
               "ngắn gọn; rồi TIẾP TỤC đúng phần việc đang dở, không bắt đầu lại từ đầu và không coi việc là đã xong.")


class Member:
    def __init__(self, hub: Hub, role: str, project: Path, run: str, state: Path, url: str, token: str,
                 model: str | None, permission_mode: str, claude_bin: str = "claude", isolate: bool = True):
        self.hub, self.role, self.project, self.run, self.state = hub, role, project, run, state
        self.url, self.token, self.model, self.mode, self.claude_bin = url, token, model, permission_mode, claude_bin
        self.session = str(uuid.uuid4())
        self.proc: subprocess.Popen | None = None
        self.isolate = isolate
        if isolate:
            self.cwd, self.branch = worktree.ensure_worktree(project, run, role)
            self.base = worktree.git(project, "rev-parse", "HEAD").stdout.strip()
        else:  # làm thẳng trong thư mục dự án đã chọn
            self.cwd, self.branch, self.base = project, "", ""
        hub.members[role]["branch"] = self.branch
        hub.members[role]["model"] = model or ""
        self.model_dirty = False  # đổi model: lần giao việc kế tiếp khởi động lại tiến trình, nối tiếp phiên cũ
        self.has_session = False
        self.inflight = ""  # lượt đã gửi cho tiến trình mà chưa có kết quả: giao lại nếu tiến trình chết giữa chừng
        self.retries = 0
        hub.emit("session", role=role, session=self.session, cwd=str(self.cwd))
        self.pending: list[str] = []
        self.busy = False
        self.reported = False
        self.cost_seen = 0.0
        self.lock = threading.RLock()

    # ------------------------------------------------------------------ cấu hình riêng của vai trò
    def _settings(self) -> Path:
        """Quyền và hook của vai trò (khai báo ở .claude/agents/<vai>.md và .claude/team.settings.json) cộng quyền dùng công cụ MCP của đội."""
        base = {"permissions": roles.merged_permissions(self.role), "hooks": roles.merged_hooks(self.role)}
        perm = base.setdefault("permissions", {})
        perm.setdefault("allow", []).append("mcp__crew__*")
        guard = f"PYTHONPATH={shlex.quote(str(Path(__file__).resolve().parent.parent))} {shlex.quote(sys.executable)} -m monitor.guard " \
                f"{shlex.quote(str(settings.path_for(self.project)))}"
        base.setdefault("hooks", {}).setdefault("PreToolUse", []).append(
            {"matcher": "Skill|WebSearch|WebFetch", "hooks": [{"type": "command", "command": guard}]})
        out = self.state / "members" / f"{self.role}.settings.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(base, ensure_ascii=False, indent=2))
        return out

    def _mcp_config(self) -> Path:
        cfg = {"mcpServers": {"crew": {
            "command": sys.executable, "args": ["-m", "monitor.mcp_bridge"],
            "env": {"CREW_HUB_URL": self.url, "CREW_TOKEN": self.token, "CREW_ROLE": self.role,
                    "PYTHONPATH": str(Path(__file__).resolve().parent.parent)}}}}
        out = self.state / "members" / f"{self.role}.mcp.json"
        out.write_text(json.dumps(cfg, indent=2))
        return out

    def _session_saved(self) -> bool:
        """Phiên chỉ nối tiếp được (--resume) khi claude đã lưu nó; tiến trình vừa khởi động rồi bị dừng thì chưa có gì để nối."""
        base = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
        return any(base.glob(f"*/{self.session}.jsonl"))

    def _command(self) -> list[str]:
        prompt = prompts.build(self.role, self.hub.members[self.role]["title"], self.branch, self.hub.team_roster(), list(self.hub.members),
                               self.hub.config["lang"], self.hub.config["manager"],
                               memory.read(self.project) if self.role == LEADER else "", direct=not self.isolate)
        cmd = [self.claude_bin, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
               "--include-hook-events", "--setting-sources", "project", "--settings", str(self._settings()),
               "--mcp-config", str(self._mcp_config()), "--strict-mcp-config", "--permission-mode", self.mode,
               "--append-system-prompt", prompt,
               "--resume" if self.has_session else "--session-id", self.session, "--name", f"crew-{self.role}"]
        cmd += ["--plugin-dir", str(roles.build_plugin(self.role, self.state / "members" / f"{self.role}-plugin"))]
        if self.model:
            cmd += ["--model", self.model]
        return cmd

    # ------------------------------------------------------------------ vòng đời
    def _start(self) -> None:
        if self.has_session and not self._session_saved():
            self.has_session = False  # dùng lại đúng mã phiên nhưng tạo mới thay vì nối tiếp
        state = self.state / "members" / f"{self.role}-state"
        env = {**os.environ, "CREW_ROLE": self.role, "CREW_WORKTREE": str(self.cwd), "CLAUDE_PROJECT_DIR": str(self.cwd),
               "GUARDRAILS_STATE_DIR": str(state), "GUARDRAILS_AUTO": "1", "CREW_HUB": "1",
               "CREW_GRANTS_FILE": str(self.state / "grants.json")}
        env["GUARDRAILS_EXTRA_ALLOWED"] = os.pathsep.join(filter(None, [os.environ.get("GUARDRAILS_EXTRA_ALLOWED"), str(roles.CLAUDE)]))
        logs = self.state / "logs"
        logs.mkdir(parents=True, exist_ok=True)
        self.proc = subprocess.Popen(self._command(), cwd=self.cwd, env=env, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=open(logs / f"{self.role}.err", "a"),
                                     text=True, bufsize=1)
        threading.Thread(target=self._read, args=(self.proc,), daemon=True).start()

    def deliver(self, frm: str, kind: str, text: str, preempt: bool = False) -> None:
        """Hub gọi khi có tin gửi tới người này. Tin được xếp hàng và đưa vào thành một lượt khi họ rảnh.
        preempt=True (mặc định với tin của người dùng): nếu đang giữa một lượt thì ngắt lượt đó để trả lời ngay, rồi tiếp tục việc dở."""
        label = {"task": "giao việc", "report": "báo cáo", "human": "người dùng", "chat": "trao đổi"}.get(kind, kind)
        with self.lock:
            self.pending.append(f"[Từ {frm} · {label}]\n{text}")
            self.reported = self.reported and kind != "task"
            if (preempt or kind == "human") and self.busy:
                self.pending.append(RESUME_NOTE)
                self._interrupt()
        self._pump()

    def _interrupt(self) -> None:
        """Dừng lượt đang chạy (tiến trình vẫn sống, phiên giữ nguyên); sự kiện kết quả sẽ giải phóng hàng chờ."""
        p = self.proc
        if not p or p.poll() is not None:
            return
        req = {"type": "control_request", "request_id": uuid.uuid4().hex, "request": {"subtype": "interrupt"}}
        try:
            p.stdin.write(json.dumps(req) + "\n")
            p.stdin.flush()
        except OSError:
            pass

    def _pump(self) -> None:
        with self.lock:
            if self.busy or not self.pending:
                return
            turn, self.pending = "\n\n".join(self.pending), []
            if self.model_dirty and self.proc and self.proc.poll() is None:
                old, self.proc = self.proc, None  # tiến trình cũ tự dừng; phiên được nối tiếp bằng --resume với model mới
                try:
                    old.stdin.close()
                    old.terminate()
                except OSError:
                    pass
            self.model_dirty = False
            if not self.proc or self.proc.poll() is not None:
                self._start()
            self.busy = True
            self.inflight = turn
            self.hub.set_status(self.role, "working", "nhận việc")
            line = json.dumps({"type": "user", "message": {"role": "user", "content": turn}}, ensure_ascii=False)
            try:
                self.proc.stdin.write(line + "\n")
                self.proc.stdin.flush()
            except OSError as exc:
                self.busy = False
                self.hub.set_status(self.role, "offline", f"lỗi gửi: {exc}")

    def _read(self, proc: subprocess.Popen) -> None:
        for line in proc.stdout:
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            self.has_session = True
            self._handle(ev)
        with self.lock:
            lost = proc is self.proc and self.busy and self.inflight and self.retries < 2
            if proc is self.proc or self.proc is None:
                self.busy = False
            if lost:  # chết khi chưa trả kết quả: giao lại lượt đó cho tiến trình mới
                self.retries += 1
                self.pending.insert(0, self.inflight)
                self.has_session = self.has_session and self._session_saved()
            self.inflight = ""
        if proc is self.proc:
            self.hub.set_status(self.role, "offline", "tiến trình đã dừng" + (", đang giao lại việc" if lost else ""))
        if lost:
            self._pump()

    def _handle(self, ev: dict) -> None:
        t = ev.get("type")
        if t == "assistant":
            for b in ev.get("message", {}).get("content", []):
                if b.get("type") == "tool_use":
                    self.hub.emit("trace", role=self.role, kind="tool", name=b["name"].replace("mcp__crew__", ""),
                                  text=json.dumps(b.get("input", {}), ensure_ascii=False)[:600])
                    self.hub.set_status(self.role, "working", short(b["name"].replace("mcp__crew__", ""), b.get("input", {})))
                elif b.get("type") == "text" and b.get("text", "").strip():
                    self.hub.emit("trace", role=self.role, kind="text", text=b["text"][:2000])
                elif b.get("type") == "thinking" and b.get("thinking", "").strip():
                    self.hub.emit("trace", role=self.role, kind="thinking", text=b["thinking"][:800])
        elif t == "user" and isinstance(ev.get("message", {}).get("content"), list):
            for b in ev["message"]["content"]:
                if b.get("type") == "tool_result":
                    c = b.get("content")
                    if isinstance(c, list):
                        c = " ".join(x.get("text", "") for x in c if isinstance(x, dict))
                    self.hub.emit("trace", role=self.role, kind="result", error=bool(b.get("is_error")), text=str(c or "")[:500])
        elif t == "system" and ev.get("subtype") == "hook_response" and ev.get("outcome") in ("error", "blocked"):
            self.hub.emit("hook", role=self.role, hook=ev.get("hook_name", ""), outcome=ev["outcome"],
                          detail=(ev.get("stderr") or ev.get("output") or "")[:400])
            self.hub.blocked(self.role, ev.get("hook_name", ""), (ev.get("stderr") or ev.get("output") or "")[:400])
        elif t == "result":
            cost = float(ev.get("total_cost_usd") or 0)
            self.hub.add_cost(self.role, max(0.0, cost - self.cost_seen))
            self.cost_seen = cost
            with self.lock:
                self.busy = False
                if ev.get("is_error") and "No conversation found" in str(ev.get("result") or ev.get("errors") or "") and self.retries < 2:
                    self.retries += 1  # nối tiếp phiên không được: làm lại lượt này bằng phiên mới
                    self.pending.insert(0, self.inflight)
                    self.has_session = False
                else:
                    self.retries = 0
                self.inflight = ""
            self.hub.set_status(self.role, "done" if self.reported else "idle", "đã nộp báo cáo" if self.reported else "")
            self._pump()

    def set_model(self, model: str) -> None:
        """Model dùng từ lần giao việc kế tiếp (tiến trình đang chạy được khởi động lại khi rảnh)."""
        with self.lock:
            if model != (self.model or ""):
                self.model, self.model_dirty = model or None, True
        self.hub.set_model(self.role, model)

    def stop(self) -> None:
        p = self.proc
        if p and p.poll() is None:
            try:
                p.stdin.close()
                p.terminate()
            except OSError:
                pass
        self.hub.set_status(self.role, "offline", "")
