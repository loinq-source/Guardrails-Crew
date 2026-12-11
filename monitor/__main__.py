from __future__ import annotations

import argparse
import json
import os
import signal
import socket
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

from . import ready
from .personas import LANGS
from .server import serve
from .team import DEPTS, Team


def free_port(want: int) -> int:
    """Dùng cổng yêu cầu nếu rảnh, không thì lấy một cổng bất kỳ còn trống."""
    for port in (want, 0):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", port))
                return s.getsockname()[1]
            except OSError:
                continue
    raise SystemExit("không tìm được cổng trống")


def alive(project: Path) -> str | None:
    """URL của đội đang chạy cho dự án này (nếu có và còn trả lời)."""
    try:
        url = json.loads((project / ".crewhub" / "server.json").read_text())["url"]
        urllib.request.urlopen(url + "/api/state", timeout=2).read()
        return url
    except Exception:  # noqa: BLE001
        return None


def stop_running(project: Path) -> None:
    """Dừng đội đang chạy cho dự án (như Ctrl+C: nó tự dừng các thành viên) rồi chờ nó tắt."""
    try:
        pid = int(json.loads((project / ".crewhub" / "server.json").read_text())["pid"])
        os.kill(pid, signal.SIGINT)
    except (OSError, ValueError, KeyError):
        return
    for _ in range(40):
        if not alive(project):
            return
        time.sleep(.25)
    raise SystemExit("đội cũ chưa tắt; hãy dừng nó bằng Ctrl+C ở terminal đang chạy")


def last_file() -> Path:
    return Path(os.environ.get("CREWHUB_HOME") or Path.home() / ".local" / "share" / "crewhub") / "last-project"


def is_tool_dir(path: Path) -> bool:
    """Thư mục mã nguồn của chính Crew Hub (không phải dự án của người dùng)."""
    return (path / "monitor" / "__main__.py").is_file() and (path / ".claude" / "agents").is_dir()


def outside_crewhub(path: Path) -> Path:
    """Đứng trong worktree cũ của đội (<dự án>/.crewhub/...) thì quay về thư mục dự án thật."""
    for parent in (path, *path.parents):
        if parent.name == ".crewhub":
            return parent.parent
    return path


def pick_project(given: str | None) -> Path:
    """--project nếu có; không có thì thư mục hiện tại, trừ khi đó là thư mục tool: lấy dự án đã chọn lần trước, không có thì báo lỗi."""
    if given:
        return outside_crewhub(Path(given).expanduser().resolve())
    here = outside_crewhub(Path.cwd().resolve())
    if not is_tool_dir(here):
        return here
    try:
        last = Path(last_file().read_text().strip())
    except OSError:
        last = None
    if last and last.is_dir():
        print(f"Đang đứng trong thư mục của tool; dùng dự án đã chọn lần trước: {last}")
        return outside_crewhub(last.resolve())
    raise SystemExit("Đang đứng trong thư mục của tool, chưa biết dự án nào. Chạy: crewhub <phòng ban> --project <thư mục dự án>")


def main() -> int:
    if sys.argv[1:2] == ["check"]:  # crewhub check [--project DIR]
        ap = argparse.ArgumentParser(prog="crewhub check")
        ap.add_argument("--project", default=".")
        return ready.main(Path(ap.parse_args(sys.argv[2:]).project).resolve())
    ap = argparse.ArgumentParser(prog="crewhub", description="Ứng dụng web điều phối một đội Claude Code theo phòng ban.")
    ap.add_argument("team", choices=list(DEPTS), help="phòng ban: " + ", ".join(DEPTS))
    ap.add_argument("--project", help="thư mục git repo của dự án (mặc định: thư mục hiện tại; nếu đang ở thư mục của tool thì dùng dự án lần trước)")
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--model", help="model cho mọi thành viên (mặc định: của claude)")
    ap.add_argument("--mode", default="acceptEdits", help="permission-mode của claude cho thành viên (mặc định acceptEdits)")
    ap.add_argument("--lang", choices=list(LANGS), help="ngôn ngữ của đội; bỏ qua màn hình chọn ngôn ngữ")
    ap.add_argument("--manager", default="", help="tên để các thành viên gọi bạn")
    ap.add_argument("--worktree", action="store_true", help="mỗi thành viên làm trong git worktree và nhánh crew/* riêng (mặc định: làm thẳng trong thư mục dự án)")
    ap.add_argument("--restart", action="store_true", help="dừng đội đang chạy cho dự án này rồi mở đội mới (nạp lời nhắc và vai trò mới)")
    ap.add_argument("--no-open", action="store_true", help="không tự mở trình duyệt")
    a = ap.parse_args()
    project = pick_project(a.project)
    running = alive(project)
    if running and a.restart:
        stop_running(project)
        running = None
    if running:
        print(f"Đã có đội đang chạy cho dự án này tại {running}. Muốn đội mới (vai trò, lời nhắc mới): crewhub {a.team} --restart")
        if not a.no_open:
            webbrowser.open(running)
        return 0
    a.port = free_port(a.port)
    try:
        team = Team(project, a.team, f"http://127.0.0.1:{a.port}", a.model, a.mode, isolate=a.worktree)
    except (RuntimeError, ValueError) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 2
    try:
        last_file().parent.mkdir(parents=True, exist_ok=True)
        last_file().write_text(str(project))
    except OSError:
        pass
    if a.lang:
        team.configure(a.lang, a.manager)
    srv = serve(team, a.port)
    url = f"http://localhost:{a.port}"
    info = project / ".crewhub" / "server.json"
    info.write_text(json.dumps({"pid": os.getpid(), "url": url, "team": a.team}))
    print(f"Đội {a.team} sẵn sàng tại {url}  (Ctrl+C để dừng)")
    if not a.no_open:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        team.stop()
        info.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
