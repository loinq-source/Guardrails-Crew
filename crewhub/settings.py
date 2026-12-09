"""Cài đặt đội: từng thành viên được hay không được dùng skill nào và công cụ web nào.

Lưu ở <dự án>/.crewhub/team-settings.json dưới dạng danh sách mục BỊ TẮT của từng vai trò (mặc định mọi thứ bật).
Hook `crewhub.guard` đọc file này mỗi lần thành viên gọi công cụ, nên thay đổi có hiệu lực ngay cả với người đang chạy.
"""
from __future__ import annotations

import json
import os
import re
import threading
from pathlib import Path

ROLES_DIR = Path(__file__).resolve().parent / "roles"
WEB = ("WebSearch", "WebFetch")
FILE = "team-settings.json"
_lock = threading.Lock()


def role_dir(role: str) -> Path:
    return ROLES_DIR / ("leader" if role == "leader" else f"role-{role}")


def skills_of(role: str) -> list[dict]:
    out = []
    for path in sorted((role_dir(role) / "skills").glob("*/SKILL.md")):
        head = path.read_text(encoding="utf-8").removeprefix("---\n").partition("\n---\n")[0]
        about = re.search(r"^description:\s*(.*)$", head, re.M)
        out.append({"id": "skill:" + path.parent.name, "kind": "skill", "name": path.parent.name,
                    "about": (about.group(1).strip().strip("\"'") if about else "")[:200]})
    return out


def items_of(role: str) -> list[dict]:
    return skills_of(role) + [{"id": "web:" + w, "kind": "web", "name": w, "about": ""} for w in WEB]


def path_for(project: Path) -> Path:
    return project / ".crewhub" / FILE


def load(path: Path) -> dict[str, list[str]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {r: [i for i in v if isinstance(i, str)] for r, v in data.items() if isinstance(v, list)}
    except (OSError, ValueError, AttributeError):
        return {}


def _save(path: Path, data: dict[str, list[str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def state(path: Path, roles: list[str]) -> list[dict]:
    off = load(path)
    return [{"role": r, "items": [{**i, "on": i["id"] not in off.get(r, [])} for i in items_of(r)]} for r in roles]


def change(path: Path, roles: list[str], body: dict) -> None:
    """Một công tắc, hoặc khôi phục mặc định. ValueError nếu không hợp lệ."""
    with _lock:
        if body.get("reset") is True:
            _save(path, {})
            return
        role, item, on = body.get("role"), body.get("id"), body.get("on")
        if role not in roles or not isinstance(on, bool) or item not in [i["id"] for i in items_of(role)]:
            raise ValueError("công tắc không hợp lệ")
        data = load(path)
        cur = set(data.get(role, []))
        (cur.discard if on else cur.add)(item)
        data[role] = sorted(cur)
        _save(path, data)


def blocked(path: Path, role: str, tool: str, args: dict) -> str | None:
    """Lý do chặn nếu thành viên đang bị tắt mục mà lời gọi này dùng, ngược lại None."""
    if tool == "Skill":
        name = str(args.get("skill") or args.get("name") or "").split(":")[-1]
        need = "skill:" + name
    elif tool in WEB:
        need = "web:" + tool
    else:
        return None
    if need in load(path).get(role, []):
        return f"'{need[need.index(':') + 1:]}' đang bị tắt cho vai trò {role} trong Cài đặt đội / is switched off for {role} in team settings. Làm tiếp không dùng nó và báo leader nếu cần."
    return None
