"""notify-leader: báo leader khi agent tự dừng hoặc ghi câu hỏi mới vào QUESTIONS.md."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    ev = g.read_event()
    root = g.CTX["root"]
    name = ev.get("hook_event_name")
    if name == "Stop":
        if g.is_halted():
            g.notify("stopped", "agent bị dừng hẳn: " + g.halt_file().read_text().strip())
        elif not g.pending_work(root):
            g.notify("stopped", "agent tự dừng vì hết việc")
    elif ev.get("tool_name") in g.WRITE_TOOLS:
        if any(Path(p).name == "QUESTIONS.md" for p in g.tool_paths(ev["tool_name"], ev.get("tool_input") or {})):
            g.notify("new-question", "agent vừa ghi câu hỏi mới vào QUESTIONS.md")
    g.allow()


main()
