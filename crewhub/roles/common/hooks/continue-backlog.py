"""continue-backlog: Stop. Chỉ chạy ở chế độ tự động; còn việc thì không cho dừng."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    g.read_event()
    root = g.CTX["root"]
    if not g.is_auto() or g.stop_requested(root):
        g.allow()
    pending = g.pending_work(root)
    if pending:
        g.audit("continue", reason=pending[0], detail=pending[1])
        sys.stderr.write(f"[guardrails] chưa được dừng: {pending[1]}\n")
        sys.exit(2)
    g.allow()


main()
