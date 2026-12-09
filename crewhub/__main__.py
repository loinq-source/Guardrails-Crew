from __future__ import annotations

import argparse
import sys
import webbrowser
from pathlib import Path

from .server import serve
from .team import DEPTS, Team


def main() -> int:
    ap = argparse.ArgumentParser(prog="crewhub", description="Ứng dụng web điều phối một đội Claude Code theo phòng ban.")
    ap.add_argument("team", choices=list(DEPTS), help="phòng ban: " + ", ".join(DEPTS))
    ap.add_argument("--project", default=".", help="thư mục git repo của dự án (mặc định: thư mục hiện tại)")
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--model", help="model cho mọi thành viên (mặc định: của claude)")
    ap.add_argument("--mode", default="acceptEdits", help="permission-mode của claude cho thành viên (mặc định acceptEdits)")
    ap.add_argument("--no-open", action="store_true", help="không tự mở trình duyệt")
    a = ap.parse_args()
    try:
        team = Team(Path(a.project), a.team, f"http://127.0.0.1:{a.port}", a.model, a.mode)
    except (RuntimeError, ValueError) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 2
    srv = serve(team, a.port)
    url = f"http://localhost:{a.port}"
    print(f"Đội {a.team} sẵn sàng tại {url}  (Ctrl+C để dừng)")
    if not a.no_open:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        team.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
