"""Máy chủ MCP (stdio) mà mỗi thành viên nạp. Nó không làm gì ngoài việc chuyển lời gọi công cụ tới hub qua HTTP."""
from __future__ import annotations

import json
import os
import sys
import urllib.request

ROLE = os.environ.get("CREW_ROLE", "")
URL = os.environ.get("CREW_HUB_URL", "")
TOKEN = os.environ.get("CREW_TOKEN", "")

TOOLS = {
    "send_message": ("Nhắn một thành viên khác (hoặc 'human' nếu bạn là leader).",
                     {"to": "Vai trò nhận, ví dụ backend, qa, leader, human", "text": "Nội dung tin",
                      "needs_reply": "(leader gửi human) true nếu bạn đang chờ người dùng trả lời trước khi làm tiếp",
                      "model": "(leader giao việc) haiku | sonnet | opus: model cho người nhận, theo cỡ việc; bỏ trống để giữ nguyên"}, ["to", "text"]),
    "report": ("Báo cáo xong việc cho leader: đã làm gì, file đổi, cách kiểm tra, việc còn dở. Hệ thống tự commit worktree của bạn.",
               {"text": "Nội dung báo cáo"}, ["text"]),
    "list_team": ("Xem trạng thái các thành viên.", {}, []),
    "merge_member": ("(Leader) Gộp nhánh đã được duyệt của một nhân viên vào nhánh của leader.",
                     {"role": "Vai trò cần gộp"}, ["role"]),
    "set_model": ("(Leader, Coordinator) Chọn model AI cho một thành viên theo cỡ việc: việc nhỏ, máy móc dùng haiku; việc thường dùng sonnet; việc khó dùng opus. Áp dụng từ lượt việc kế tiếp.",
                  {"role": "Thành viên", "model": "haiku | sonnet | opus | default"}, ["role", "model"]),
    "finish_task": ("(Leader) Báo kết quả cuối và đóng việc. Chỉ gọi khi đã kiểm tra thật. result=success cần evidence và audit (đã đối chiếu ngược với yêu cầu/dự án); result=partial cần tried và needed.",
                    {"result": "success hoặc partial", "summary": "Kết quả: đã làm gì, nhánh nào chứa thay đổi",
                     "evidence": "Bằng chứng đạt 100%: lệnh/test đã chạy và kết quả, file đổi",
                     "audit": "(success) Kết quả đối chiếu ngược với yêu cầu/đặc tả dự án: từng mục yêu cầu → đã xong ở đâu, không còn mục nào thiếu",
                     "tried": "(partial) đã thử những cách nào", "needed": "(partial) cần người dùng làm gì"}, ["result", "summary"]),
    "remember": ("(Leader) Ghi một dòng vào bộ nhớ của đội để lần chạy sau còn nhớ: quyết định, việc đã xong, việc còn dở, ghi chú về dự án.",
                 {"text": "Nội dung ngắn gọn, tự đứng được"}, ["text"]),
    "grant_access": ("(Coordinator) Cấp thêm vùng GHI tối thiểu cho một thành viên. Chỉ là ĐỀ XUẤT: leader phải hỏi người dùng và được đồng ý mới có hiệu lực. Hết khi sang lần chạy mới.",
                     {"role": "Vai trò được cấp, ví dụ frontend", "path": "Thư mục/file tương đối trong dự án, ví dụ monitor/**",
                      "reason": "Lý do cần ghi"}, ["role", "path", "reason"]),
    "revoke_access": ("(Coordinator) Gỡ vùng ghi đã cấp.", {"role": "Vai trò", "path": "Đúng đường dẫn đã cấp"}, ["role", "path"]),
    "list_grants": ("(Coordinator) Xem các vùng ghi đang được cấp thêm.", {}, []),
    "list_blocks": ("(Coordinator) Xem các lần thành viên bị hook chặn gần đây.", {}, []),
    "approve_access": ("(Leader) Duyệt đề xuất cấp quyền ghi của coordinator. CHỈ gọi sau khi đã hỏi người dùng (send_message to=human) và họ đã đồng ý; hệ thống kiểm tra.",
                       {"id": "Số của đề xuất, ví dụ 1"}, ["id"]),
    "deny_access": ("(Leader) Từ chối đề xuất cấp quyền ghi.", {"id": "Số của đề xuất", "reason": "Lý do từ chối"}, ["id"]),
    "list_requests": ("(Leader) Xem các đề xuất cấp quyền và trạng thái.", {}, []),
}
LEADER_ONLY = {"merge_member", "remember", "finish_task", "approve_access", "deny_access", "list_requests"}
COORD_ONLY = {"grant_access", "revoke_access", "list_grants", "list_blocks"}
STAFF_ONLY = {"report"}


def visible(name: str) -> bool:
    if name == "set_model":
        return ROLE in ("leader", "coordinator")
    if name in COORD_ONLY:
        return ROLE == "coordinator"
    return not (name in LEADER_ONLY and ROLE != "leader") and not (name in STAFF_ONLY and ROLE in ("leader", "coordinator"))


def call_hub(tool: str, args: dict) -> str:
    req = urllib.request.Request(URL + "/api/mcp", method="POST",
                                 data=json.dumps({"role": ROLE, "tool": tool, "args": args}).encode(),
                                 headers={"Content-Type": "application/json", "X-Crew-Token": TOKEN})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())["text"]
    except Exception as exc:  # noqa: BLE001
        return f"lỗi gọi hub: {exc}"


def reply(id_, result=None, error=None) -> None:
    msg = {"jsonrpc": "2.0", "id": id_}
    msg["error" if error else "result"] = error or result
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


def main() -> None:
    for line in sys.stdin:
        try:
            m = json.loads(line)
        except ValueError:
            continue
        method, id_ = m.get("method"), m.get("id")
        if method == "initialize":
            reply(id_, {"protocolVersion": m.get("params", {}).get("protocolVersion", "2024-11-05"),
                        "capabilities": {"tools": {}}, "serverInfo": {"name": "crew", "version": "1"}})
        elif method == "tools/list":
            reply(id_, {"tools": [
                {"name": n, "description": d, "inputSchema": {"type": "object", "required": req,
                 "properties": {k: {"type": "string", "description": v} for k, v in props.items()}}}
                for n, (d, props, req) in TOOLS.items() if visible(n)]})
        elif method == "tools/call":
            p = m.get("params", {})
            text = call_hub(p.get("name", ""), p.get("arguments") or {}) if visible(p.get("name", "")) else "công cụ không dành cho vai trò này"
            reply(id_, {"content": [{"type": "text", "text": text}]})
        elif id_ is not None:
            reply(id_, error={"code": -32601, "message": "method not found"})


if __name__ == "__main__":
    main()
