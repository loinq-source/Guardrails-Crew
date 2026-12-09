#!/usr/bin/env python3
"""crew-tool: phần chạy thật của các lệnh /crew:* trong ứng dụng Claude Code (VS Code, desktop).

  crew-tool.py status                      xem đã cài gì, phiên bản, vai trò đang bật
  crew-tool.py role <be|qa|...|off>        bật vai trò cho dự án này (ghi .claude/settings.local.json), tắt vai trò khác
  crew-tool.py install <roles> [local|public] [dry-run]
  crew-tool.py uninstall [local|public] [dry-run]
  crew-tool.py update [check|dry-run] [local|public]   cập nhật lên tag mới nhất
  crew-tool.py doctor

Chỉ chạy khi người dùng gõ lệnh /crew:* (skill có disable-model-invocation). Không đọc secret.
`install` tải ĐÚNG TAG của plugin này về ~/.gc rồi chạy scripts/install (giống lệnh cài một dòng).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROLES = {"be": "backend", "fe": "frontend", "mb": "mobile", "qa": "qa", "ops": "devops", "sec": "security", "db": "dba", "lead": "lead", "ba": "ba", "ux": "ux", "da": "da", "doc": "doc", "pm": "pm", "cs": "cs"}  # alias ngắn -> tên vai trò, ví dụ {"be": "backend"}
MARKETPLACE = "guardrails-crew"
REPO_URL = "https://github.com/loinq-source/Guardrails-Crew"
HERE = Path(__file__).resolve().parent
VERSION = (HERE.parent / ".claude-plugin" / "plugin.json").read_text()
VERSION = json.loads(VERSION)["version"]


def opt(name: str):
    """--name giá trị (dùng cho test: --project, --home)."""
    if name in sys.argv:
        i = sys.argv.index(name)
        val = sys.argv[i + 1]
        del sys.argv[i:i + 2]
        return val
    return None


def load(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def plugin_id(role: str) -> str:
    return f"{'common' if role == 'common' else 'role-' + role}@{MARKETPLACE}"


def cmd_status(project: Path, home: Path) -> int:
    print(f"Plugin crew: phiên bản {VERSION}")
    for label, root in (("Dự án (local)", project), ("User (public, ~/.claude)", home)):
        lock = load(root / ".claude" / "crew.lock.json")
        print(f"- {label}: " + (f"đã cài {lock.get('version')}, vai trò: {', '.join(lock.get('roles', []))}" if lock else "chưa cài"))
    managed = [d for d in ("/Library/Application Support/ClaudeCode", "/etc/claude-code") if Path(d, "managed-settings.json").exists()]
    print("- Gói quản trị (managed): " + (f"đã cài ({managed[0]})" if managed else "chưa cài"))
    enabled = {}
    for f in (home / ".claude" / "settings.json", project / ".claude" / "settings.json", project / ".claude" / "settings.local.json"):
        enabled.update(load(f).get("enabledPlugins", {}))
    on = sorted(k.split("@")[0] for k, v in enabled.items() if v and k.endswith("@" + MARKETPLACE))
    print("- Plugin guardrails-crew đang bật: " + (", ".join(on) if on else "không có"))
    print("Vai trò có thể bật: " + ", ".join(f"/crew:{a} ({r})" for a, r in sorted(ROLES.items())))
    return 0


def cmd_role(project: Path, arg: str) -> int:
    if arg != "off" and arg not in ROLES:
        print(f"Vai trò không có: {arg!r}. Có: {', '.join(sorted(ROLES))}, off", file=sys.stderr)
        return 2
    path = project / ".claude" / "settings.local.json"
    data = load(path)
    enabled = data.setdefault("enabledPlugins", {})
    for role in ROLES.values():
        enabled[plugin_id(role)] = False
    if arg != "off":
        enabled[plugin_id("common")] = True
        enabled[plugin_id(ROLES[arg])] = True
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    if arg == "off":
        print("Đã tắt mọi vai trò guardrails-crew cho dự án này (lớp chung `common` giữ nguyên).")
    else:
        print(f"Đã bật vai trò {ROLES[arg]} (role-{ROLES[arg]}) và lớp chung cho dự án này, tắt các vai trò khác.")
    print("Cần có plugin trong máy: nếu chưa, chạy `/plugin marketplace add loinq-source/Guardrails-Crew` rồi cài `common` và role tương ứng.")
    print("Áp dụng ngay: gõ /reload-plugins; nếu ứng dụng chưa có lệnh này thì mở session mới.")
    return 0


def gc_dir(home: Path) -> Path:
    return home / ".gc"


def run(cmd: list[str]) -> int:
    print("$ " + " ".join(cmd), flush=True)
    return subprocess.run(cmd).returncode


def parse_scope(args: list[str]):
    scope = next((a for a in args if a in ("local", "public")), "local")
    dry = "dry-run" in args
    extra = [a for a in args if a not in ("local", "public", "dry-run")]
    return scope, dry, extra


def cmd_install(project: Path, home: Path, args: list[str]) -> int:
    scope, dry, extra = parse_scope(args)
    if len(extra) != 1 or not re.fullmatch(r"[a-z]+(,[a-z]+)*", extra[0]):
        print("Cú pháp: /crew:install <vai-trò,vai-trò> [local|public] [dry-run]   ví dụ: /crew:install be,qa public", file=sys.stderr)
        return 2
    roles = [ROLES.get(r, r) for r in extra[0].split(",")]
    if any(r not in ROLES.values() for r in roles):
        print(f"Vai trò không hợp lệ. Có: {', '.join(sorted(ROLES.values()))}", file=sys.stderr)
        return 2
    gc, tag = gc_dir(home), "v" + VERSION
    if not (gc / "scripts" / "install").exists() or subprocess.run(["git", "-C", str(gc), "describe", "--exact-match", "--tags"], capture_output=True, text=True).stdout.strip() != tag:
        if gc.exists():
            import shutil
            shutil.rmtree(gc)
        if run(["git", "clone", "-q", "-b", tag, "--depth", "1", REPO_URL, str(gc)]):
            print(f"Không tải được bản {tag}. Kiểm tra mạng, hoặc chạy lệnh cài một dòng trong README ở terminal.", file=sys.stderr)
            return 1
    cmd = [sys.executable, str(gc / "scripts" / "install"), "--scope", scope, "--roles", ",".join(roles)]
    if scope == "local":
        cmd += ["--target", str(project)]
    return run(cmd + (["--dry-run"] if dry else []))


def cmd_uninstall(project: Path, home: Path, args: list[str]) -> int:
    scope, dry, extra = parse_scope(args)
    if extra:
        print("Cú pháp: /crew:uninstall [local|public] [dry-run]", file=sys.stderr)
        return 2
    script = gc_dir(home) / "scripts" / "uninstall"
    if not script.exists():
        print("Chưa có bản tải ~/.gc nên chưa gỡ được từ đây. Chạy `/crew:install` trước, hoặc gỡ bằng terminal (xem docs/install.md).", file=sys.stderr)
        return 1
    cmd = [sys.executable, str(script), "--scope", scope]
    if scope == "local":
        cmd += ["--target", str(project)]
    return run(cmd + (["--dry-run"] if dry else []))


def latest_tag() -> str:
    r = subprocess.run(["git", "ls-remote", "--tags", "--refs", REPO_URL], capture_output=True, text=True)
    tags = [ln.split("refs/tags/")[-1] for ln in r.stdout.splitlines() if "refs/tags/" in ln]
    tags = [x for x in tags if re.fullmatch(r"v\d+\.\d+\.\d+", x)]
    return max(tags, key=lambda x: tuple(int(n) for n in x[1:].split("."))) if r.returncode == 0 and tags else ""


def cmd_update(project: Path, home: Path, args: list[str]) -> int:
    allowed = {"check": "--check", "dry-run": "--dry-run"}
    if any(a not in allowed and a not in ("local", "public") for a in args):
        print("Cú pháp: /crew:update [check] [dry-run] [local|public]", file=sys.stderr)
        return 2
    gc = gc_dir(home)
    if not (gc / "scripts" / "update").exists():  # chưa có bản tải: lấy tag mới nhất rồi để chính nó cập nhật
        tag = latest_tag()
        if not tag:
            print("Không hỏi được GitHub để tìm tag mới nhất. Kiểm tra mạng.", file=sys.stderr)
            return 1
        if gc.exists():
            import shutil
            shutil.rmtree(gc)
        if run(["git", "clone", "-q", "-b", tag, "--depth", "1", REPO_URL, str(gc)]):
            return 1
    cmd = [sys.executable, str(gc / "scripts" / "update"), "--target", str(project)]
    for a in args:
        cmd += [allowed[a]] if a in allowed else ["--scope", a]
    return run(cmd)


def cmd_doctor(project: Path, home: Path) -> int:
    script = gc_dir(home) / "scripts" / "doctor"
    if not script.exists():
        print("Chưa có bản tải ~/.gc. Chạy `/crew:install` trước để có công cụ kiểm tra.", file=sys.stderr)
        return 1
    lock_local = (project / ".claude" / "crew.lock.json").exists()
    return run([sys.executable, str(script), "--project", str(project if lock_local else home)])


def main() -> int:
    project = Path(opt("--project") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()).resolve()
    home = Path(opt("--home") or Path.home()).resolve()
    argv = sys.argv[1:]
    if not argv:
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    if cmd == "status":
        return cmd_status(project, home)
    if cmd == "role" and len(rest) == 1:
        return cmd_role(project, rest[0])
    if cmd == "install":
        return cmd_install(project, home, rest)
    if cmd == "uninstall":
        return cmd_uninstall(project, home, rest)
    if cmd == "update":
        return cmd_update(project, home, rest)
    if cmd == "doctor":
        return cmd_doctor(project, home)
    print(__doc__)
    return 2


sys.exit(main())
