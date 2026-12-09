"""review-gate: Stop. Leader chưa đánh giá hết nhánh nhân viên thì chưa được dừng (chỉ ở chế độ tự động)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    event = g.read_event() or {}
    root = g.CTX["root"]
    if not g.is_auto() or event.get("stop_hook_active"):
        g.allow()
    waiting = g.pending_reviews(root)
    if waiting:
        g.audit("review-gate", reason="còn nhánh chưa đánh giá", detail=", ".join(waiting))
        sys.stderr.write("[guardrails] chưa được dừng: còn nhánh nhân viên chưa đánh giá (" + ", ".join(waiting) +
                         "). Chạy `crew-dispatch review <nhánh> <dat|khong-dat> \"<lý do + đề xuất tối ưu>\"`\n")
        sys.exit(2)
    g.allow()


main()
