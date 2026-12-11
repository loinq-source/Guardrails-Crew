"""Team: ghép hub, worktree và các tiến trình thành viên; xử lý lời gọi công cụ MCP."""
from __future__ import annotations

import json
import secrets
import threading
import time
from pathlib import Path

from . import grants, memory, settings, worktree
from .chat import HUMAN, LEADER, Hub
from .member import Member

DEPTS = json.loads((Path(__file__).resolve().parent / "departments.json").read_text())


def staff_of(dept: str) -> list[str]:
    return [r for r in DEPTS[dept]["members"] if r != "lead"]


class Team:
    LEADER_MODE = "bypassPermissions"  # leader không bị hỏi duyệt quyền; đã có luật cấm cứng và hook chặn đọc bí mật

    def __init__(self, project: Path, dept: str, url: str, model: str | None = None, mode: str = "acceptEdits",
                 claude_bin: str = "claude", isolate: bool = True):
        if dept not in DEPTS:
            raise ValueError(f"không có phòng ban '{dept}'. Có: {', '.join(DEPTS)}")
        self.project, self.dept = project.resolve(), dept
        if not self.project.is_dir():
            raise ValueError(f"không có thư mục dự án: {self.project}")
        self.isolate = isolate
        if isolate:
            worktree.check_repo(self.project)
            worktree.ensure_ignored(self.project)
        memory.ensure(self.project)
        base, n = time.strftime("%Y%m%d-%H%M%S"), 0
        while True:  # hai đội dựng trong cùng một giây vẫn có lần chạy riêng
            self.run = base + (f"-{n}" if n else "")
            self.state = self.project / ".crewhub" / "runs" / self.run
            try:
                self.state.mkdir(parents=True)
                break
            except FileExistsError:
                n += 1
        self.token = secrets.token_urlsafe(24)
        self.hub = Hub(dept, staff_of(dept), self.state / "events.jsonl")
        self.members: dict[str, Member] = {}
        for role in self.hub.members:
            m = Member(self.hub, role, self.project, self.run, self.state, url, self.token,
                       model or (self.COORD_MODEL if role == self.COORD else None),
                       self.LEADER_MODE if role == LEADER else mode, claude_bin, isolate)
            self.members[role] = m
            self.hub.sink[role] = m.deliver
            self.hub.set_status(role, "idle")
        self.hub.emit("team", dept=dept, name=DEPTS[dept]["name"], run=self.run)
        self.settings_path = settings.path_for(self.project)
        self.grants_path = self.state / "grants.json"
        self._seen_blocks: set[tuple[str, str]] = set()
        self.hub.block_sink = self._on_block
        self.held: dict[str, list[tuple[str, str, str]]] = {}  # việc leader giao đang chờ coordinator chọn model
        self.requests: dict[int, dict] = {}  # đề xuất cấp quyền ghi chờ duyệt
        self.open_task: str | None = None  # yêu cầu đang làm: chỉ đóng khi leader gọi finish_task
        self.awaiting = False  # leader đang chờ người dùng trả lời
        self.nudges = 0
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
        """Còn ai đang làm, còn tin chờ xử lý, hoặc việc hiện tại chưa được leader báo kết quả."""
        return any(m.busy or m.pending for m in self.members.values()) or (self.open_task is not None and not self.awaiting)

    def say(self, text: str, now: bool = False) -> None:
        """Yêu cầu mới trong lúc đội còn việc cũ thì xếp hàng chờ: xong việc cũ mới giao cho leader. now=True bỏ qua hàng chờ."""
        memory.append(self.project, "yêu cầu", text, self.run)
        with self._qlock:
            if not now and self.busy():
                self.queue.append(text)
                self.hub.emit("message", frm=HUMAN, to=LEADER, kind="human", text=text, queued=True)
                self.hub.emit("queue", count=len(self.queue))
                self.members[LEADER].deliver("hệ thống", "chat", (
                    f"Người dùng vừa gửi yêu cầu mới: «{text[:300]}». Đội còn việc cũ chưa xong. KHÔNG bắt đầu yêu cầu mới và KHÔNG giao việc mới. "
                    "Nhắn người dùng (send_message to=human) đúng một câu xác nhận đã ghi nhận và sẽ làm ngay sau khi xong việc hiện tại, "
                    "rồi tiếp tục hoàn tất việc cũ. Hệ thống sẽ tự chuyển yêu cầu mới cho bạn khi cả đội xong việc cũ."), preempt=True)
                return
            if self.open_task is not None and self.awaiting:  # người dùng đang trả lời câu hỏi của leader, không phải yêu cầu mới
                self.awaiting = False
            else:
                self.open_task, self.awaiting, self.nudges = text, False, 0
        self.hub.post(HUMAN, LEADER, text, "human")  # hub.post giao cho leader; leader đang bận thì bị ngắt lượt (preempt)

    NUDGE_MAX = 6
    NUDGE = ("[Hệ thống] Đội đang rảnh nhưng bạn CHƯA báo kết quả cho người dùng, nên việc chưa được coi là xong. Nếu chưa đạt 100%: tìm nguyên nhân, "
             "nghĩ cách khác, giao lại việc, nhờ coordinator mở thêm quyền ghi, tra cứu thêm (đọc toàn bộ dự án, tìm web), rồi làm tiếp. Nếu cần người dùng quyết "
             "(quyền nguy hiểm, thiếu thông tin) thì hỏi bằng send_message(to=human, needs_reply=true). Khi đã đạt: gọi finish_task kèm bằng chứng.")

    def _on_status(self, role: str, status: str) -> None:
        if role != LEADER and status not in ("idle", "done", "offline"):
            self.nudges = 0  # đội đang tiến triển: chỉ đếm các lần nhắc liên tiếp mà không ai làm gì thêm
        if status in ("idle", "done", "offline") and (self.queue or self.open_task is not None):
            t = threading.Timer(2.0, self._after_quiet)  # chờ một nhịp rồi kiểm tra lại, tránh lúc giao việc giữa chừng
            t.daemon = True
            t.start()

    def _after_quiet(self) -> None:
        with self._qlock:
            if self.open_task is not None and not self.awaiting and not any(m.busy or m.pending for m in self.members.values()):
                if self.nudges < self.NUDGE_MAX:
                    self.nudges += 1
                    self.members[LEADER].deliver("hệ thống", "chat", self.NUDGE)
                    return
                self.hub.emit("message", frm="hệ thống", to=HUMAN, kind="report",
                              text=f"Trưởng nhóm đã dừng sau {self.NUDGE_MAX} lần nhắc liên tiếp mà đội không tiến triển thêm và chưa báo kết quả. Anh xem lại phần việc đang dở rồi cho đội làm tiếp.")
                memory.append(self.project, "dừng dở", self.open_task or "", self.run)
                self.open_task = None
        self._release_next()

    def _release_next(self) -> None:
        with self._qlock:
            if not self.queue or self.busy():
                return
            text = self.queue.pop(0)
            self.open_task, self.awaiting, self.nudges = text, False, 0
            self.hub.emit("queue", count=len(self.queue))
            self.members[LEADER].deliver(HUMAN, "human", f"(yêu cầu này đã chờ việc trước xong) {text}")

    def release_now(self) -> None:
        """Người dùng chọn làm ngay: chuyển mọi yêu cầu đang chờ cho leader, không đợi việc cũ."""
        with self._qlock:
            pending, self.queue = self.queue, []
            if pending:
                self.open_task, self.awaiting, self.nudges = pending[-1], False, 0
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
                note = ""
                if role == LEADER and to != HUMAN:
                    model = str(args.get("model", "")).strip()
                    if model:
                        res = self.set_model(to, model)
                        if not res.startswith("đã"):
                            return res
                        note = f" ({res})"
                held = role == LEADER and kind == "task" and not note and self._route_model(to, text)
                self.hub.post(role, to, text, kind, hold=held)
                if held:
                    self.held.setdefault(to, []).append((role, kind, text))
                    threading.Timer(self.HOLD_SECS, self._release_held, (to,)).start()
                if role == LEADER and to != HUMAN and kind == "task":
                    note += "\n" + self.workload()
                if role == LEADER and to == HUMAN:
                    self.awaiting = args.get("needs_reply") in (True, "true", "True", 1)
                    memory.append(self.project, "leader báo", text, self.run)
                return f"đã gửi cho {to}{note}"
            if tool == "finish_task":
                return self._finish(role, args)
            if tool == "remember":
                if role != LEADER:
                    return "chỉ leader được ghi bộ nhớ đội"
                text = str(args.get("text", "")).strip()
                if not text:
                    return "text rỗng"
                memory.append(self.project, "ghi nhớ", text, self.run)
                return "đã ghi vào bộ nhớ đội"
            if tool == "report":
                if role == LEADER:
                    return "leader dùng send_message(to='human')"
                text = str(args.get("text", "")).strip()
                self.members[role].reported = True
                tail = ""
                if self.isolate:
                    sha = worktree.commit_all(self.members[role].cwd, role, f"{role}: {text.splitlines()[0][:70] if text else 'cập nhật'}")
                    files = worktree.changed_files(self.members[role].cwd, self.members[role].base)
                    tail = f"\n\nNhánh {self.members[role].branch}" + (f", commit {sha}" if sha else ", không có thay đổi mới")
                    tail += f"; file đổi: {', '.join(files[:20]) or 'không'}"
                self.hub.post(role, LEADER, text + tail, "report")
                return "đã gửi báo cáo cho leader"
            if tool in ("approve_access", "deny_access", "list_requests"):
                if role != LEADER:
                    return "chỉ leader được duyệt"
                if tool == "list_requests":
                    return "\n".join(f"#{r['id']} {r['status']}: {r['role']} ghi {r['glob']} — {r['reason']}" for r in self.requests.values()) or "chưa có đề xuất nào"
                try:
                    rid = int(args.get("id"))
                except (TypeError, ValueError):
                    return "id không hợp lệ"
                return self.decide(rid, tool == "approve_access", LEADER, str(args.get("reason", "")))
            if tool in ("grant_access", "revoke_access", "list_grants", "list_blocks"):
                return self._coordinate(role, tool, args)
            if tool == "list_team":
                return "\n".join(f"{r}: {m['status']} {m['activity']} | việc đã giao {m['tasks']} | model {m.get('model') or 'mặc định'}".strip()
                                  for r, m in self.hub.members.items())
            if tool == "set_model":
                if role not in (LEADER, self.COORD):
                    return "chỉ leader và coordinator được chọn model cho thành viên"
                target = str(args.get("role", "")).strip()
                res = self.set_model(target, str(args.get("model", "")).strip())
                self._release_held(target)  # việc đang chờ chọn model được giao ngay
                return res
            if tool == "merge_member":
                if role != LEADER:
                    return "chỉ leader được gộp"
                target = str(args.get("role", "")).strip()
                if target not in self.members or target == LEADER:
                    return f"không có nhân viên '{target}'"
                if not self.isolate:
                    return f"không cần gộp: {target} làm thẳng trong thư mục dự án"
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
        if any(r["status"] == "pending" and (r["role"], r["glob"]) == (target, glob) for r in self.requests.values()):
            return f"đã có đề xuất cấp {target} quyền ghi {glob} đang chờ duyệt"
        rid = len(self.requests) + 1
        danger = grants.risk(glob, reason)
        self.requests[rid] = {"id": rid, "role": target, "glob": glob, "reason": reason[:300], "ts": time.time(), "status": "pending", "danger": danger}
        self.hub.emit("grant", action="request", id=rid, role=target, glob=glob, by=self.COORD, reason=reason[:300], danger=danger)
        if not danger:  # an toàn: leader tự duyệt như người dùng sẽ làm, không làm phiền người dùng
            out = self.decide(rid, True, LEADER, auto=True)
            return out + f" Hãy chờ hệ thống báo {target} rồi mới coi là đã được cấp."
        self.members[LEADER].deliver(self.COORD, "chat", (
            f"[Đề xuất cấp quyền #{rid} · NGUY HIỂM: {danger}] Điều phối xin cấp cho {target} quyền ghi {glob}. Lý do: {reason[:300]}\n"
            f"Quyền này không tự duyệt được: PHẢI hỏi ý kiến người dùng trước. Nhắn người dùng (send_message to=human) nêu rõ "
            f"ai, ghi vào đâu, vì sao, rủi ro gì, rồi chờ họ trả lời. Khi họ đồng ý gọi approve_access(id={rid}); không đồng ý gọi deny_access(id={rid}, reason). "
            f"Hệ thống từ chối approve_access nếu bạn chưa hỏi và chưa nhận được trả lời. Người dùng cũng có thể bấm duyệt thẳng trên giao diện."))
        return f"đề xuất #{rid} nguy hiểm ({danger}); đã gửi leader, leader phải hỏi người dùng. Chưa nhắn {target} là đã được cấp."

    def asked_user(self, req: dict) -> bool:
        """Leader đã hỏi người dùng sau khi có đề xuất, và người dùng đã trả lời sau câu hỏi đó."""
        asked = False
        for e in self.hub.events:
            if e["type"] != "message" or e["ts"] < req["ts"]:
                continue
            if e["frm"] == LEADER and e["to"] == HUMAN:
                asked = True
            elif asked and e["frm"] == HUMAN and not e.get("queued"):
                return True
        return False

    def decide(self, rid: int, approve: bool, by: str, reason: str = "", auto: bool = False) -> str:
        """by='human' duyệt thẳng; by=leader chỉ được khi quyền không nguy hiểm (auto) hoặc người dùng đã được hỏi và đã trả lời."""
        req = self.requests.get(rid)
        if not req:
            return f"không có đề xuất #{rid}"
        if req["status"] != "pending":
            return f"đề xuất #{rid} đã {'được cấp' if req['status'] == 'granted' else 'bị từ chối'}"
        if by == LEADER and approve and not auto and req.get("danger") is not None and not self.asked_user(req):
            return (f"chưa được duyệt #{rid}: bạn chưa hỏi người dùng hoặc họ chưa trả lời. Nhắn người dùng (send_message to=human) "
                    f"nêu ai, ghi vào đâu, vì sao, chờ họ đồng ý rồi mới gọi lại approve_access.")
        req["status"] = "granted" if approve else "denied"
        if approve:
            grants.add(self.grants_path, req["role"], req["glob"])
        self.hub.emit("grant", action="grant" if approve else "deny", id=rid, role=req["role"], glob=req["glob"], by=by, reason=reason[:300])
        who = "người dùng" if by == HUMAN else "leader (mức an toàn, tự duyệt)" if auto else "leader (đã hỏi người dùng)"
        msg = (f"Đề xuất #{rid} (quyền ghi {req['glob']} cho {req['role']}) đã được {who} " +
               (f"đồng ý, có hiệu lực ngay." if approve else f"từ chối. {reason[:200]}"))
        for r in {self.COORD, req["role"]} | ({LEADER} if by == HUMAN else set()):
            if r in self.members:
                self.members[r].deliver("hệ thống", "chat", msg)
        return msg

    MODELS = ("haiku", "sonnet", "opus")
    COORD_MODEL = "sonnet"  # coordinator chỉ cần đọc, cân nhắc ngắn; không dùng model cao nhất
    HOLD_SECS = 25.0  # chờ coordinator chọn model tối đa chừng này rồi giao việc luôn

    def _route_model(self, to: str, text: str) -> bool:
        """Việc leader giao mà chưa chọn model: nhờ coordinator chọn trước khi người nhận bắt đầu, để việc nhẹ không dùng model đắt.
        Trả True nếu việc được giữ lại chờ chọn (coordinator đang rảnh)."""
        coord = self.members.get(self.COORD)
        if not coord or to in (self.COORD, LEADER) or to not in self.members or coord.busy or coord.pending:
            return False
        coord.deliver("hệ thống", "chat", (
            f"[Chọn model] Leader sắp giao việc cho {to} (model hiện tại: {self.members[to].model or 'mặc định'}): «{text[:600]}». "
            f"Gọi NGAY set_model(role='{to}', model=...) một lần rồi dừng, không nhắn ai: haiku cho việc nhẹ (đọc file, tìm kiếm, liệt kê, "
            "chạy lệnh kiểm tra, sửa nhỏ có sẵn cách làm); sonnet cho việc thường (viết/sửa code, test, tài liệu); opus chỉ cho việc khó "
            "(thiết kế, lỗi chưa rõ nguyên nhân, bảo mật, di chuyển dữ liệu). Việc đang chờ bạn chọn, tối đa vài giây."))
        return True

    def _release_held(self, to: str) -> None:
        with self._qlock:
            items = self.held.pop(to, [])
        sink = self.hub.sink.get(to)
        for frm, kind, text in items:
            if sink:
                sink(frm, kind, text)

    def set_model(self, target: str, model: str) -> str:
        """Leader chọn model cho một thành viên theo cỡ việc: việc nhỏ dùng model rẻ để khỏi tốn token. '' hoặc 'default' = mặc định của tài khoản."""
        if target not in self.members or target == LEADER:
            return f"không đổi model được cho '{target}'. Thành viên: {', '.join(r for r in self.members if r != LEADER)}"
        model = "" if model.lower() in ("", "default", "mặc định") else model.lower()
        if model and model not in self.MODELS and not model.startswith("claude-"):
            return f"model không hợp lệ '{model}'. Chọn: {', '.join(self.MODELS)} hoặc default"
        self.members[target].set_model(model)
        return f"đã đặt model {model or 'mặc định'} cho {target}" + ("" if not self.members[target].proc else "; áp dụng từ lượt việc kế tiếp")

    def workload(self) -> str:
        """Số việc đã giao cho từng thành viên, để leader chia đều."""
        staff = {r: m["tasks"] for r, m in self.hub.members.items() if r not in (LEADER, self.COORD)}
        least = min(staff.values()) if staff else 0
        free = [r for r, n in staff.items() if n == least]
        return "Việc đã giao: " + ", ".join(f"{r} {n}" for r, n in staff.items()) + f". Ít việc nhất: {', '.join(free)}. Giao đều, đừng dồn cho một người."

    def _finish(self, role: str, args: dict) -> str:
        """Leader báo kết quả cuối và đóng việc. success cần bằng chứng; partial cần nêu đã thử gì và cần gì từ người dùng."""
        if role != LEADER:
            return "chỉ leader được đóng việc"
        result = str(args.get("result", "")).strip().lower()
        summary, evidence = str(args.get("summary", "")).strip(), str(args.get("evidence", "")).strip()
        tried, needed = str(args.get("tried", "")).strip(), str(args.get("needed", "")).strip()
        audit = str(args.get("audit", "")).strip()
        if result not in ("success", "partial") or not summary:
            return "result phải là success hoặc partial và có summary"
        working = [r for r, m in self.members.items() if r != LEADER and (m.busy or m.pending)]
        if working:
            return f"chưa đóng được: {', '.join(working)} còn đang làm. Chờ họ báo cáo, đánh giá và gộp xong rồi gọi lại."
        if result == "success" and not evidence:
            return "success cần evidence: lệnh/test đã chạy và kết quả, file đã đổi, nhánh. Kiểm tra thật rồi gọi lại."
        if result == "success" and not audit:
            return ("success cần audit: ĐỐI CHIẾU NGƯỢC toàn bộ kết quả với yêu cầu/đặc tả dự án (ví dụ PROJECT.md): liệt kê từng mục yêu cầu và nó đã xong ở đâu. "
                    "Mục nào còn thiếu thì giao làm tiếp, chưa gọi finish_task.")
        if result == "partial" and not (tried and needed):
            return "partial cần tried (đã thử những cách nào) và needed (cần người dùng làm gì). Chưa thử hết cách thì làm tiếp, đừng dừng."
        text = ("✅ Hoàn thành 100%\n" if result == "success" else "⚠️ Chưa xong hết\n") + summary
        text += f"\nBằng chứng: {evidence}" if evidence else ""
        text += f"\nĐối chiếu với yêu cầu: {audit}" if audit and result == "success" else ""
        text += f"\nĐã thử: {tried}\nCần anh: {needed}" if result == "partial" else ""
        self.hub.post(LEADER, HUMAN, text, "report")
        memory.append(self.project, "kết quả " + result, summary + (f" | còn: {needed}" if needed else ""), self.run)
        with self._qlock:
            self.open_task, self.awaiting = None, False
        threading.Timer(1.5, self._release_next).start()
        return "đã báo kết quả và đóng việc"

    def stop(self) -> None:
        for m in self.members.values():
            m.stop()
