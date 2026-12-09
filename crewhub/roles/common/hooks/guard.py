"""guard: PreToolUse. Chặn file nhạy cảm, đường dẫn ngoài project, lệnh phá huỷ, đụng cấu hình agent."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    ev = g.read_event()
    root, cwd = g.CTX["root"], ev.get("cwd") or g.CTX["root"]
    tool = ev.get("tool_name")
    if not tool:
        g.deny("thiếu tool_name trong sự kiện; chặn", count=False)
    if g.is_halted():
        g.deny("agent đã bị dừng (halt) và chờ leader xử lý; không thực hiện thêm thao tác nào", count=False)
    ti = ev.get("tool_input") or {}
    problem = None
    if tool == "Bash":
        problem = g.command_problem(ti.get("command", ""), root, cwd)
    elif tool in g.WRITE_TOOLS or tool in g.READ_TOOLS:
        problem = g.file_tool_problem(tool, ti, root, cwd)
    if problem:
        g.deny(problem[0], incident=problem[1])
    g.reset_blocks()
    g.allow()


main()
