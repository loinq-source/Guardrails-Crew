"""config-watch: ConfigChange. Không nạp cấu hình project/người dùng bị sửa giữa chừng khi agent chạy tự động."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    ev = g.read_event()
    source = ev.get("source") or ""
    if source == "policy_settings":
        g.allow()
    msg = f"cấu hình ({source}) bị sửa trong lúc agent đang chạy: {ev.get('file_path', '')}"
    if g.is_auto():
        g.deny("không nạp cấu hình đã bị đổi giữa chừng; " + msg, incident=True)
    g.audit("config-change", source=source, detail=msg)
    g.allow()


main()
