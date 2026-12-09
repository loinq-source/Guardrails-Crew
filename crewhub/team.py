"""Team: ghép hub, worktree và các tiến trình thành viên; xử lý lời gọi công cụ MCP."""
from __future__ import annotations

import json
import secrets
import time
from pathlib import Path

from . import worktree
from .hub import HUMAN, LEADER, Hub
from .member import Member

DEPTS = json.loads((Path(__file__).resolve().parent / "departments.json").read_text())


def staff_of(dept: str) -> list[str]:
    return [r for r in DEPTS[dept]["members"] if r != "lead"]


class Team:
    def __init__(self, project: Path, dept: str, url: str, model: str | None = None, mode: str = "acceptEdits",
                 claude_bin: str = "claude"):
        if dept not in DEPTS:
            raise ValueError(f"không có phòng ban '{dept}'. Có: {', '.join(DEPTS)}")
        self.project, self.dept = project.resolve(), dept
        worktree.check_repo(self.project)
        worktree.ensure_ignored(self.project)
        self.run = time.strftime("%Y%m%d-%H%M%S")
        self.state = self.project / ".crewhub" / "runs" / self.run
        self.state.mkdir(parents=True)
        self.token = secrets.token_urlsafe(24)
        self.hub = Hub(dept, staff_of(dept), self.state / "events.jsonl")
        self.members: dict[str, Member] = {}
        for role in self.hub.members:
            m = Member(self.hub, role, self.project, self.run, self.state, url, self.token, model, mode, claude_bin)
            self.members[role] = m
            self.hub.sink[role] = m.deliver
            self.hub.set_status(role, "idle")
        self.hub.emit("team", dept=dept, name=DEPTS[dept]["name"], run=self.run)

    # ------------------------------------------------------------------ người dùng
    def say(self, text: str) -> None:
        self.hub.post(HUMAN, LEADER, text, "human")

    # ------------------------------------------------------------------ công cụ MCP
    def tool(self, role: str, tool: str, args: dict) -> str:
        if role not in self.members:
            return f"vai trò lạ: {role}"
        try:
            if tool == "send_message":
                to, text = str(args.get("to", "")).strip(), str(args.get("text", "")).strip()
                if not text:
                    return "text rỗng"
                kind = "chat"
                if role == LEADER and to != HUMAN:
                    kind = "task"
                elif role == LEADER:
                    kind = "report"
                self.hub.post(role, to, text, kind)
                return f"đã gửi cho {to}"
            if tool == "report":
                if role == LEADER:
                    return "leader dùng send_message(to='human')"
                text = str(args.get("text", "")).strip()
                sha = worktree.commit_all(self.members[role].cwd, role, f"{role}: {text.splitlines()[0][:70] if text else 'cập nhật'}")
                files = worktree.changed_files(self.members[role].cwd, self.members[role].base)
                self.members[role].reported = True
                tail = f"\n\nNhánh {self.members[role].branch}" + (f", commit {sha}" if sha else ", không có thay đổi mới")
                tail += f"; file đổi: {', '.join(files[:20]) or 'không'}"
                self.hub.post(role, LEADER, text + tail, "report")
                return "đã gửi báo cáo cho leader"
            if tool == "list_team":
                return "\n".join(f"{r}: {m['status']} {m['activity']}".strip() for r, m in self.hub.members.items())
            if tool == "merge_member":
                if role != LEADER:
                    return "chỉ leader được gộp"
                target = str(args.get("role", "")).strip()
                if target not in self.members or target == LEADER:
                    return f"không có nhân viên '{target}'"
                ok, out = worktree.merge(self.members[LEADER].cwd, self.members[target].branch, f"Gộp {target} vào leader")
                self.hub.emit("merge", role=target, ok=ok, detail=out[:400])
                return f"đã gộp {target}" if ok else f"xung đột, đã huỷ gộp: {out[:600]}"
        except ValueError as exc:
            return f"bị từ chối: {exc}"
        return f"không có công cụ {tool}"

    def stop(self) -> None:
        for m in self.members.values():
            m.stop()
