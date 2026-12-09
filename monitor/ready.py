"""Kiểm tra sẵn sàng: máy còn thiếu gì để đội chạy được. Mỗi mục có id ổn định để giao diện tự dịch."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


def _run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired):
        return None


def run(project: Path | None = None) -> list[dict]:
    out = [{"id": "python", "ok": sys.version_info >= (3, 9), "detail": sys.version.split()[0]}]
    git = shutil.which("git")
    out.append({"id": "git", "ok": bool(git), "detail": git or ""})
    claude = shutil.which("claude")
    out.append({"id": "claude", "ok": bool(claude), "detail": claude or ""})
    if claude:
        r = _run([claude, "auth", "status"])
        out.append({"id": "login", "ok": bool(r and r.returncode == 0 and '"loggedIn": false' not in r.stdout), "detail": ""})
    if project is not None and git:
        r = _run([git, "rev-parse", "HEAD"], project)
        out.append({"id": "repo", "ok": bool(r and r.returncode == 0), "detail": str(project)})
    return out


def main(project: Path) -> int:
    hints = {"python": "cần Python 3.9 trở lên", "git": "cài git", "claude": "cài Claude Code (lệnh 'claude')",
             "login": "đăng nhập: chạy 'claude' rồi /login", "repo": "dự án phải là git repo đã có ít nhất một commit"}
    names = {"python": "Python", "git": "git", "claude": "Claude Code", "login": "Đăng nhập Claude Code", "repo": "Dự án git có commit"}
    items = run(project)
    for i in items:
        print(f"  {'OK   ' if i['ok'] else 'THIẾU'} {names[i['id']]}" + ("" if i["ok"] else f"  ({hints[i['id']]})"))
    return 0 if all(i["ok"] for i in items) else 1
