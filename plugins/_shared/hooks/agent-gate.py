"""agent-gate: chỉ session leader dùng. Trước khi giao: chỉ cho gọi nhân viên của phòng mình. Sau khi nhân viên xong: ghi "chờ đánh giá"."""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402

READ_ONLY_TYPES = ("Explore", "Plan")


def members(root: str) -> list[str]:
    dept = os.environ.get("CREW_DEPT", "")
    try:
        crew = Path(root, ".claude", "crew")
        data = json.loads((crew / "departments.json").read_text())
        lock = json.loads(Path(root, ".claude", "crew.lock.json").read_text())
    except (OSError, ValueError):
        return []
    installed = set(lock.get("roles", []))
    return [m for m in (data.get(dept) or {}).get("members", []) if m in installed]


def role_of(event: dict) -> str:
    return str((event.get("tool_input") or {}).get("subagent_type", "")).split(":")[-1]


def main():
    event = g.read_event()
    root = g.CTX["root"]
    if event.get("agent_id"):  # nhân viên không giao việc tiếp (không lồng nhau)
        g.deny("Nhân viên không giao việc cho nhân viên khác; hỏi đồng nghiệp bằng SendMessage hoặc báo leader.", count=False)
    role = role_of(event)
    if event.get("hook_event_name") == "PostToolUse":
        if role in members(root):
            key = g.record_pending_review(root, role, str((event.get("tool_input") or {}).get("description", "")))
            sys.stdout.write(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext":
                f"BẮT BUỘC: đánh giá kết quả của {role} bằng `crew-dispatch review {key} <dat|khong-dat> \"<lý do + đề xuất tối ưu>\"` "
                "trước khi merge, mở PR hay dừng."}}))
        g.allow()
    if role not in members(root) and role not in READ_ONLY_TYPES:
        g.deny(f"chỉ giao việc cho nhân viên của phòng ({', '.join(members(root)) or 'chưa có ai'}) bằng subagent_type dept-leader:<vai-trò>. "
               "Việc của phòng khác nhờ trưởng phòng đó bằng `crew-dispatch ask`", count=False)
    limit = int(os.environ.get("CREW_DISPATCH_MAX", "12"))
    run = re.sub(r"[^A-Za-z0-9_-]", "", os.environ.get("CREW_RUN", "manual")) or "manual"
    count = Path(root, ".claude", "crew-state", f"agents-{run}.count")
    done = int(count.read_text()) if count.exists() and count.read_text().strip().isdigit() else 0
    if role in members(root) and done >= limit:
        g.deny(f"đã giao {limit} việc trong lần chạy này (CREW_DISPATCH_MAX); dừng, báo người dùng và chờ quyết định", count=False)
    if role in members(root):
        count.parent.mkdir(parents=True, exist_ok=True)
        count.write_text(str(done + 1))
    g.allow()


main()
