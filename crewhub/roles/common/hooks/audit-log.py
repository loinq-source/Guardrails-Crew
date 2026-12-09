"""audit-log: PostToolUse. Ghi lại lệnh và file Claude đã đụng tới để truy vết."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    ev = g.read_event()
    ti = ev.get("tool_input") or {}
    fields = {}
    if ev.get("tool_name") == "Bash":
        fields["command"] = str(ti.get("command", ""))[:500]
    else:
        fields["files"] = g.tool_paths(ev.get("tool_name", ""), ti)
    if not g.audit("tool", **fields):
        sys.stderr.write("[guardrails] không ghi được nhật ký audit; chặn theo nguyên tắc lỗi thì chặn\n")
        sys.exit(2)
    sys.exit(0)


main()
