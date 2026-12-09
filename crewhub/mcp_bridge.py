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
                     {"to": "Vai trò nhận, ví dụ backend, qa, leader, human", "text": "Nội dung tin"}, ["to", "text"]),
    "report": ("Báo cáo xong việc cho leader: đã làm gì, file đổi, cách kiểm tra, việc còn dở. Hệ thống tự commit worktree của bạn.",
               {"text": "Nội dung báo cáo"}, ["text"]),
    "list_team": ("Xem trạng thái các thành viên.", {}, []),
    "merge_member": ("(Leader) Gộp nhánh đã được duyệt của một nhân viên vào nhánh của leader.",
                     {"role": "Vai trò cần gộp"}, ["role"]),
}
LEADER_ONLY = {"merge_member"}
STAFF_ONLY = {"report"}


def visible(name: str) -> bool:
    return not (name in LEADER_ONLY and ROLE != "leader") and not (name in STAFF_ONLY and ROLE == "leader")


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
