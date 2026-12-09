"""Thư viện dùng chung cho setup, install-managed, doctor, uninstall (chỉ stdlib; không tải gì từ internet)."""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PLUGINS = REPO / "plugins"
MARK = "guardrails-crew"
MANAGED_HOOKS = ("guard", "sensitive-read-block", "config-watch", "integrity-check", "audit-log")
COMMON_BASE_VAR = "${CLAUDE_PLUGIN_ROOT}"


def version() -> str:
    return (REPO / "VERSION").read_text().strip()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def default_managed_dir() -> Path:
    return Path("/Library/Application Support/ClaudeCode" if sys.platform == "darwin" else "/etc/claude-code")


def discover_roles() -> dict:
    """{tên: {alias, dir}} đọc từ scope.json của từng plugin role."""
    roles = {}
    for d in sorted(PLUGINS.glob("role-*")):
        scope = d / "scope.json"
        if scope.is_file():
            data = json.loads(scope.read_text())
            roles[data.get("role", d.name[5:])] = {"alias": data.get("alias", "cc-" + d.name[5:]), "dir": d.name}
    return roles


def departments() -> dict:
    return json.loads((REPO / "departments.json").read_text())


def resolve_dept(slug: str) -> list[str]:
    """Mọi vai trò của một phòng ban (theo departments.json); mỗi lần cài đúng một phòng."""
    deps = departments()
    if slug not in deps:
        raise SystemExit(f"phòng ban không tồn tại: {slug}. Có: {', '.join(deps)}")
    have = discover_roles()
    return [m for m in deps[slug]["members"] if m in have]


def depts_of_roles(roles) -> list[str]:
    """Phòng ban chứa các vai trò này (cho bản cài cũ chỉ ghi vai trò)."""
    return [s for s, d in departments().items() if set(d["members"]) & set(roles)]


def resolve_roles(spec: str) -> list[str]:
    roles = discover_roles()
    by_alias = {v["alias"]: k for k, v in roles.items()}
    by_alias.update({v["alias"][3:]: k for k, v in roles.items()})
    out = []
    for item in [s.strip() for s in spec.split(",") if s.strip()]:
        name = item if item in roles else by_alias.get(item)
        if not name:
            raise SystemExit(f"role không tồn tại: {item}. Có: {', '.join(sorted(roles))}")
        out.append(name)
    return out


def common_hooks() -> dict:
    return json.loads((PLUGINS / "common" / "hooks" / "hooks.json").read_text())["hooks"]


def render_hooks(base: str, only: tuple | None = None) -> dict:
    """Thay ${CLAUDE_PLUGIN_ROOT} bằng `base` (đã gồm dấu nháy phù hợp trong lệnh)."""
    hooks = json.loads(json.dumps(common_hooks()).replace(COMMON_BASE_VAR, base))
    if only is None:
        return hooks
    out = {}
    for event, groups in hooks.items():
        kept = []
        for grp in groups:
            hs = [h for h in grp["hooks"] if any(f"/hooks/{n}.py" in h["command"] for n in only)]
            if hs:
                kept.append({**grp, "hooks": hs})
        if kept:
            out[event] = kept
    return out


def deny_rules(kinds=("secrets", "prod", "agent_config", "destructive")) -> list[str]:
    data = json.loads((REPO / "managed" / "deny-rules.json").read_text())
    return [r for k in kinds for r in data[k]]


def tree_manifest(base: Path, exclude=("MANIFEST.sha256", "FINGERPRINT")) -> str:
    lines = []
    for p in sorted(base.rglob("*")):
        if p.is_file() and p.name not in exclude and "__pycache__" not in p.parts:
            lines.append(f"{sha256_file(p)}  {p.relative_to(base).as_posix()}")
    return "\n".join(lines) + "\n"


def sha_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


class Report:
    """Ghi lại mọi file đã tạo hoặc sửa; hỗ trợ chạy thử (--dry-run) và sao lưu trước khi sửa."""

    def __init__(self, dry: bool, backup_dir: Path | None = None):
        self.dry, self.backup_dir = dry, backup_dir
        self.created: list[str] = []
        self.modified: list[str] = []
        self.removed: list[str] = []
        self.notes: list[str] = []

    def _backup(self, path: Path):
        if self.backup_dir and path.exists() and not self.dry:
            dest = self.backup_dir / (path.name + "." + hashlib.sha256(str(path).encode()).hexdigest()[:6])
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)

    def write(self, path: Path, content: str | bytes, mode: int | None = None, label=None):
        path = Path(path)
        data = content.encode() if isinstance(content, str) else content
        existed = path.exists()
        if existed and path.read_bytes() == data:
            if mode is not None and not self.dry:
                path.chmod(mode)
            return False
        (self.modified if existed else self.created).append(label or str(path))
        if not self.dry:
            self._backup(path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            if mode is not None:
                path.chmod(mode)
        return True

    def remove(self, path: Path):
        path = Path(path)
        if not path.exists():
            return
        self.removed.append(str(path))
        if not self.dry:
            self._backup(path) if path.is_file() else None
            shutil.rmtree(path) if path.is_dir() else path.unlink()

    def print(self):
        tag = "[chạy thử] " if self.dry else ""
        for title, items in (("Tạo mới", self.created), ("Sửa", self.modified), ("Xoá", self.removed)):
            if items:
                print(f"{tag}{title} ({len(items)}):")
                for i in items:
                    print(f"  {i}")
        for n in self.notes:
            print(f"Ghi chú: {n}")
        if not (self.created or self.modified or self.removed):
            print(f"{tag}Không có gì thay đổi.")


def block_markers(style: str):
    if style == "html":
        return f"<!-- >>> {MARK} >>> -->", f"<!-- <<< {MARK} <<< -->"
    return f"# >>> {MARK} >>>", f"# <<< {MARK} <<<"


def upsert_block(text: str, block: str, style: str = "hash") -> str:
    start, end = block_markers(style)
    new = f"{start}\n{block.rstrip()}\n{end}\n"
    if start in text and end in text:
        head, rest = text.split(start, 1)
        tail = rest.split(end, 1)[1].lstrip("\n")
        return head + new + (("\n" + tail) if tail else "")
    sep = "" if not text or text.endswith("\n\n") else ("\n" if text.endswith("\n") else "\n\n")
    return text + sep + new


def remove_block(text: str, style: str = "hash") -> str:
    start, end = block_markers(style)
    if start not in text or end not in text:
        return text
    head, rest = text.split(start, 1)
    tail = rest.split(end, 1)[1].lstrip("\n")
    return (head.rstrip("\n") + "\n" + (("\n" + tail) if tail else "")) if head.strip() or tail else tail


def load_json(path: Path, default=None):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {} if default is None else default


def dumps(data) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def stamp() -> str:
    return datetime.datetime.now().strftime("%Y%m%d-%H%M%S")


def project_root(arg: str | None) -> Path:
    return Path(os.path.realpath(arg or os.getcwd()))
