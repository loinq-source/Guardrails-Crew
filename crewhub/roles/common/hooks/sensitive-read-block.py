"""sensitive-read-block: PreToolUse. Từ chối đọc/tìm file nhạy cảm và hướng agent ghi vào QUESTIONS.md."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    ev = g.read_event()
    root, cwd = g.CTX["root"], ev.get("cwd") or g.CTX["root"]
    tool, ti = ev.get("tool_name"), ev.get("tool_input") or {}
    if not tool:
        g.deny("thiếu tool_name trong sự kiện; chặn", count=False)
    hits = []
    if tool == "Bash":
        for seg in g.split_segments(ti.get("command", "")):
            words, _ = g.strip_wrappers(g.words_of(seg))
            echo = bool(words) and words[0] in ("echo", "printf")
            hits += g.sensitive_tokens(seg, redirect_only=echo)
    elif tool in g.READ_TOOLS:
        problem = g.file_tool_problem(tool, ti, root, cwd)
        if problem and "nhạy cảm" in problem[0]:
            hits.append(problem[0])
    if hits:
        g.deny("từ chối đọc file nhạy cảm. Không dừng chờ: ghi vào QUESTIONS.md (cần thông tin gì, cho việc nào, "
               "vì sao) rồi chuyển sang việc khác; leader sẽ cung cấp giá trị giả hoặc đã làm sạch")
    g.allow()


main()
