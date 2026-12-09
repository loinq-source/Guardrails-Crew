"""Team: ghép hub, worktree và các tiến trình thành viên; xử lý lời gọi công cụ MCP."""
from __future__ import annotations

import json
import secrets
import threading
import time
from pathlib import Path

from . import grants, settings, worktree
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
        self.settings_path = settings.path_for(self.project)
        self.grants_path = self.state / "grants.json"
        self._seen_blocks: set[tuple[str, str]] = set()
        self.hub.block_sink = self._on_block
        self.queue: list[str] = []  # yêu cầu mới của người dùng đang chờ việc cũ xong
        self._qlock = threading.RLock()
        self.hub.status_sink = self._on_status

    COORD = "coordinator"

    def _on_block(self, role: str, hook: str, detail: str) -> None:
        """Hook chặn việc ghi ngoài vùng của một thành viên: báo ngay cho coordinator (một lần cho mỗi lý do, tối đa 40 lần mỗi lượt chạy)."""
        if self.COORD not in self.members or role == self.COORD or "ngoài scope" not in detail:
            return
        key = (role, detail[:160])
        if key in self._seen_blocks or len(self._seen_blocks) >= 40:
            return
        self._seen_blocks.add(key)
        who = self.hub.members[role]["name"]
        self.members[self.COORD].deliver(role, "chat", f"[Tự động] {who} ({role}) bị hook chặn:\n{detail}\n"
                                         f"Nếu việc này hợp lý, hãy cấp vùng ghi tối thiểu bằng grant_access rồi nhắn lại {role}.")

    def grant_list(self) -> list[dict]:
        return [{**g, "name": self.hub.members[g["role"]]["name"]} for g in grants.listing(self.grants_path) if g["role"] in self.hub.members]

    def revoke(self, role: str, glob: str) -> bool:
        ok = role in self.members and grants.remove(self.grants_path, role, glob)
        if ok:
            self.hub.emit("grant", action="revoke", role=role, glob=glob, by="human")
        return ok

    def configure(self, lang: str, manager: str) -> None:
        """Chọn ngôn ngữ và cách gọi người dùng; chỉ được trước lệnh đầu tiên vì lời nhắc của thành viên dựng lúc họ bắt đầu."""
        if any(m.proc for m in self.members.values()):
            raise ValueError("đội đã bắt đầu làm việc; chạy đội mới để đổi ngôn ngữ")
        self.hub.configure(lang, manager)

    def team_settings(self) -> list[dict]:
        out = []
        for item in settings.state(self.settings_path, list(self.hub.members)):
            m = self.hub.members[item["role"]]
            out.append({**item, "name": m["name"], "title": m["title"]})
        return out

    def change_settings(self, body: dict) -> None:
        settings.change(self.settings_path, list(self.hub.members), body)

    # ------------------------------------------------------------------ người dùng
    def busy(self) -> bool:
        """Còn ai đang làm hoặc còn tin chờ xử lý: việc hiện tại chưa xong."""
        return any(m.busy or m.pending for m in self.members.values())

    def say(self, text: str, now: bool = False) -> None:
        """Yêu cầu mới trong lúc đội còn việc cũ thì xếp hàng chờ: xong việc cũ mới giao cho leader. now=True bỏ qua hàng chờ."""
        with self._qlock:
            if not now and self.busy():
                self.queue.append(text)
                self.hub.emit("message", frm=HUMAN, to=LEADER, kind="human", text=text, queued=True)
                self.hub.emit("queue", count=len(self.queue))
                self.members[LEADER].deliver("hệ thống", "chat", (
                    f"Người dùng vừa gửi yêu cầu mới: «{text[:300]}». Đội còn việc cũ chưa xong. KHÔNG bắt đầu yêu cầu mới và KHÔNG giao việc mới. "
                    "Nhắn người dùng (send_message to=human) đúng một câu xác nhận đã ghi nhận và sẽ làm ngay sau khi xong việc hiện tại, "
                    "rồi tiếp tục hoàn tất việc cũ. Hệ thống sẽ tự chuyển yêu cầu mới cho bạn khi cả đội xong việc cũ."))
                return
        self.hub.post(HUMAN, LEADER, text, "human")

    def _on_status(self, role: str, status: str) -> None:
        if self.queue and status in ("idle", "done", "offline"):
            t = threading.Timer(1.5, self._release_next)  # chờ một nhịp rồi kiểm tra lại, tránh lúc giao việc giữa chừng
            t.daemon = True
            t.start()

    def _release_next(self) -> None:
        with self._qlock:
            if not self.queue or self.busy():
                return
            text = self.queue.pop(0)
            self.hub.emit("queue", count=len(self.queue))
            self.members[LEADER].deliver(HUMAN, "human", f"(yêu cầu này đã chờ việc trước xong) {text}")

    def release_now(self) -> None:
        """Người dùng chọn làm ngay: chuyển mọi yêu cầu đang chờ cho leader, không đợi việc cũ."""
        with self._qlock:
            pending, self.queue = self.queue, []
            self.hub.emit("queue", count=0)
            for text in pending:
                self.members[LEADER].deliver(HUMAN, "human", text)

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
            if tool in ("grant_access", "revoke_access", "list_grants", "list_blocks"):
                return self._coordinate(role, tool, args)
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

    def _coordinate(self, role: str, tool: str, args: dict) -> str:
        if role != self.COORD:
            return "chỉ coordinator được dùng công cụ này"
        if tool == "list_grants":
            g = grants.listing(self.grants_path)
            return "\n".join(f"{x['role']}: ghi {x['glob']}" for x in g) or "chưa cấp thêm gì"
        if tool == "list_blocks":
            hooks = [e for e in self.hub.events if e["type"] == "hook"][-15:]
            return "\n".join(f"[{e['role']}] {e['hook']}: {e['detail'][:300]}" for e in hooks) or "chưa có lần chặn nào"
        target = str(args.get("role", "")).strip()
        if target not in self.members or target in (LEADER, self.COORD):
            return f"không cấp được cho '{target}'. Thành viên: {', '.join(r for r in self.members if r not in (LEADER, self.COORD))}"
        glob = grants.clean(str(args.get("path", "")), self.members[target].cwd)
        if tool == "revoke_access":
            if not self.revoke(target, glob):
                return f"{target} không có quyền ghi {glob}"
            return f"đã gỡ quyền ghi {glob} của {target}"
        reason = str(args.get("reason", "")).strip()
        if not reason:
            return "cần nêu lý do"
        grants.add(self.grants_path, target, glob)
        self.hub.emit("grant", action="grant", role=target, glob=glob, by=self.COORD, reason=reason[:300])
        return f"đã cấp cho {target} quyền ghi {glob}, có hiệu lực ngay. Hãy nhắn {target} biết."

    def stop(self) -> None:
        for m in self.members.values():
            m.stop()
