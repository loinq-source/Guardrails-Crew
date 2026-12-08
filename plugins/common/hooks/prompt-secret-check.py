"""prompt-secret-check: UserPromptSubmit. Chặn prompt có dán API key, token, mật khẩu."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    ev = g.read_event()
    prompt = ev.get("prompt") or ""
    found = g.scan_secrets(prompt)
    if found:
        kinds = sorted({k for k, _ in found})
        g.deny("prompt có vẻ chứa secret (" + ", ".join(kinds) + "). Xoá giá trị thật khỏi prompt, dùng giá trị giả "
               "hoặc mô tả bằng lời; nếu secret đã lộ hãy đổi nó ngay", count=False)
    g.allow()


main()
