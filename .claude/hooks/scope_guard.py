"""scope_guard: PreToolUse. Chỉ cho ghi trong vùng ghi của vai trò (CREW_ROLE, khai báo ở .claude/agents/<vai>.md), chặn lệnh cấm của vai trò.

Đối số tuỳ chọn: chế độ (vd `qa`: chỉ được ghi file test).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guardlib as g  # noqa: E402

g.scope_guard_main(sys.argv[1] if len(sys.argv) > 1 else "default")
