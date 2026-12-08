"""secret-scan: PostToolUse sau Edit/Write. Quét secret trong file vừa sửa (không in giá trị secret)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    ev = g.read_event()
    root = g.CTX["root"]
    found = []
    for rel in g.edited_files(ev, root):
        path = Path(root) / rel
        if not path.is_file() or path.stat().st_size > 2_000_000:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        found += [f"{rel}:{line} ({kind})" for kind, line in g.scan_secrets(text)]
    if found:
        g.deny("phát hiện secret trong file vừa sửa, hãy xoá và dùng biến môi trường hoặc giá trị giả: " + "; ".join(found[:10]))
    g.allow()


main()
