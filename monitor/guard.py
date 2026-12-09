"""Hook PreToolUse của thành viên: chặn skill và công cụ web đã bị tắt trong Cài đặt đội.

Chạy: python3 -m monitor.guard <file team-settings.json>; vai trò lấy từ biến môi trường CREW_ROLE.
Không đọc được cấu hình thì cho qua (cài đặt chỉ hạn chế thêm, không phải ranh giới bảo mật).
"""
import json
import os
import sys
from pathlib import Path

from .settings import blocked


def main() -> int:
    try:
        event = json.load(sys.stdin)
        reason = blocked(Path(sys.argv[1]), os.environ.get("CREW_ROLE", ""), event.get("tool_name", ""), event.get("tool_input") or {})
    except Exception:  # noqa: BLE001
        return 0
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
