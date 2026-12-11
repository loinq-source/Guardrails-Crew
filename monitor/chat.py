"""Hub: trạng thái của đội, luồng tin nhắn và sự kiện. Không biết gì về HTTP hay tiến trình claude."""
from __future__ import annotations

import json
import threading
import time
from pathlib import Path

from .personas import DEFAULT_LANG, LANGS, name_of, title_of

HUMAN = "human"
LEADER = "leader"


class Hub:
    """Mọi thay đổi đều thành một sự kiện có số thứ tự; giao diện và file nhật ký đọc cùng luồng đó."""

    def __init__(self, team: str, members: list[str], log_path: Path | None = None):
        self.team = team
        self.config = {"lang": DEFAULT_LANG, "manager": "", "configured": False}
        self.members = {LEADER: self._new(LEADER)}
        for role in members:
            self.members[role] = self._new(role)
        self.events: list[dict] = []
        self.lock = threading.RLock()
        self.cond = threading.Condition(self.lock)
        self.log_path = log_path
        self.status_sink = None  # callable(role, status) sau mỗi lần đổi trạng thái
        self.block_sink = None  # callable(role, hook, detail) khi một hook chặn thành viên
        self.sink = {}  # role -> callable(text) nhận tin gửi tới thành viên (do member manager gắn vào)
        if log_path:
            log_path.parent.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _new(role: str, lang: str = DEFAULT_LANG) -> dict:
        return {"role": role, "name": name_of(role, lang), "title": title_of(role, lang), "status": "offline", "activity": "",
                "tasks": 0, "messages": 0, "cost": 0.0, "branch": None, "model": ""}

    # ------------------------------------------------------------------ sự kiện
    def emit(self, etype: str, /, **data) -> dict:
        with self.cond:
            ev = {"seq": len(self.events) + 1, "ts": time.time(), "type": etype, **data}
            self.events.append(ev)
            if self.log_path:
                with self.log_path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(ev, ensure_ascii=False) + "\n")
            self.cond.notify_all()
            return ev

    def wait_events(self, since: int, timeout: float = 15.0) -> list[dict]:
        with self.cond:
            if len(self.events) <= since:
                self.cond.wait(timeout)
            return self.events[since:]

    def snapshot(self) -> dict:
        with self.lock:
            return {"team": self.team, "members": list(self.members.values()), "seq": len(self.events)}

    # ------------------------------------------------------------------ trạng thái thành viên
    def set_status(self, role: str, status: str, activity: str = "") -> None:
        with self.lock:
            m = self.members[role]
            changed = (m["status"], m["activity"]) != (status, activity)
            m["status"], m["activity"] = status, activity
        if changed:
            self.emit("status", role=role, name=m["name"], title=m["title"], status=status, activity=activity, model=m.get("model", ""))
            if self.status_sink:
                self.status_sink(role, status)

    def set_model(self, role: str, model: str) -> None:
        with self.lock:
            m = self.members[role]
            m["model"] = model
        self.emit("status", role=role, name=m["name"], title=m["title"], status=m["status"], activity=m["activity"], model=model)

    def add_cost(self, role: str, usd: float) -> None:
        with self.lock:
            self.members[role]["cost"] += usd

    # ------------------------------------------------------------------ tin nhắn
    def allowed(self, frm: str, to: str) -> str | None:
        """Trả về lý do bị từ chối, hoặc None nếu được gửi. Nhân viên báo cáo cho leader hoặc nhắn đồng nghiệp;
        chỉ leader nói với người dùng."""
        if to not in self.members and to != HUMAN:
            return f"không có thành viên '{to}'. Thành viên: {', '.join(self.members)}, human"
        if to == frm:
            return "không nhắn cho chính mình"
        if to == HUMAN and frm not in (LEADER, HUMAN):
            return "chỉ leader được nói với người dùng; hãy dùng report để báo cáo cho leader"
        return None

    def post(self, frm: str, to: str, text: str, kind: str = "chat", hold: bool = False) -> dict:
        """kind: task (giao việc), report (báo cáo xong), chat (trao đổi), human (người dùng ra lệnh)."""
        err = self.allowed(frm, to)
        if err:
            raise ValueError(err)
        with self.lock:
            if frm in self.members:
                self.members[frm]["messages"] += 1
            if kind == "task" and to in self.members:
                self.members[to]["tasks"] += 1
        ev = self.emit("message", frm=frm, to=to, kind=kind, text=text)
        sink = self.sink.get(to)
        if sink and not hold:  # hold: tin đã ghi vào cuộc trò chuyện nhưng chưa giao cho người nhận
            sink(frm, kind, text)
        return ev

    def configure(self, lang: str, manager: str) -> None:
        """Ngôn ngữ và cách gọi người dùng; đặt tên nhân vật theo ngôn ngữ và báo giao diện."""
        if lang not in LANGS:
            raise ValueError("ngôn ngữ không hỗ trợ")
        with self.lock:
            self.config = {"lang": lang, "manager": manager.strip()[:40], "configured": True}
            for r, m in self.members.items():
                m["name"], m["title"] = name_of(r, lang), title_of(r, lang)
        self.emit("config", **self.config)
        for r, m in list(self.members.items()):
            self.emit("status", role=r, name=m["name"], title=m["title"], status=m["status"], activity=m["activity"])

    def blocked(self, role: str, hook: str, detail: str) -> None:
        if self.block_sink:
            self.block_sink(role, hook, detail)

    def team_roster(self) -> str:
        return "\n".join(f"- {r}: {m['name']}, {m['title']}" for r, m in self.members.items() if r != LEADER)
