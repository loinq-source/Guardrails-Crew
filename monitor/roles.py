"""Vai trò đọc từ thư mục .claude (cùng bố cục đội ccp): .claude/agents/<vai>.md, .claude/skills, .claude/hooks, .claude/team.settings.json.

Frontmatter của agents/<vai>.md: name, description, skills, subagents (danh sách cách nhau dấu phẩy) và
scope, permissions, hooks (JSON một dòng). Mỗi thành viên chạy một tiến trình claude riêng, nên chỉ nạp đúng skill của vai mình
qua một thư mục plugin nhỏ dựng lúc chạy (liên kết tới .claude/skills), còn hook và quyền đi qua file settings của thành viên.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLAUDE = ROOT / ".claude"
AGENTS, SKILLS, HOOKS = CLAUDE / "agents", CLAUDE / "skills", CLAUDE / "hooks"


def _team() -> dict:
    return json.loads((CLAUDE / "team.settings.json").read_text(encoding="utf-8"))


def common_skills() -> list[str]:
    return list(_team().get("skills", []))


def common_permissions() -> dict:
    return _team().get("permissions", {})


def merged_permissions(role: str) -> dict:
    """Quyền dùng chung của đội (công cụ dev an toàn, chặn lệnh phá huỷ) cộng quyền riêng của vai trò."""
    out: dict[str, list] = {}
    for src in (common_permissions(), load(role)["permissions"]):
        for kind, items in src.items():
            out.setdefault(kind, [])
            out[kind].extend(i for i in items if i not in out[kind])
    return out


def common_hooks() -> dict:
    return _team().get("hooks", {})


def _list(value: str) -> list[str]:
    return [x.strip() for x in value.split(",") if x.strip()]


def _fields(role: str) -> dict:
    head = (AGENTS / f"{role}.md").read_text(encoding="utf-8").removeprefix("---\n").partition("\n---\n")[0]
    return {m.group(1): m.group(2) for m in re.finditer(r"^(\w+): (.*)$", head, re.M)}


def member_skills() -> list[str]:
    """Skill của mọi thành viên (vai trò không phải subagent của vai khác, trừ leader); leader dùng được tất cả."""
    fields = {p.stem: _fields(p.stem) for p in sorted(AGENTS.glob("*.md"))}
    subs = {s for f in fields.values() for s in _list(f.get("subagents", ""))}
    return list(dict.fromkeys(s for r, f in fields.items() if r != "leader" and r not in subs for s in _list(f.get("skills", ""))))


def load(role: str) -> dict:
    f = _fields(role)
    skills = _list(f.get("skills", ""))
    if role == "leader":
        skills = list(dict.fromkeys(skills + member_skills()))
    return {"name": f.get("name", role), "description": f.get("description", ""),
            "skills": skills, "subagents": _list(f.get("subagents", "")),
            "scope": json.loads(f.get("scope", "{}")), "permissions": json.loads(f.get("permissions", "{}")),
            "hooks": json.loads(f.get("hooks", "{}"))}


def with_hooks_dir(hooks: dict) -> dict:
    """Thay ${CLAUDE_HOOKS} trong lệnh hook bằng đường dẫn thật của .claude/hooks."""
    text = json.dumps(hooks).replace("${CLAUDE_HOOKS}", str(HOOKS).replace("\\", "\\\\"))
    return json.loads(text)


def merged_hooks(role: str) -> dict:
    """Hook dùng chung của đội cộng hook riêng của vai trò, đã trỏ đúng .claude/hooks. Leader chạy ở chế độ vượt quyền nên chỉ có hook chặn đọc bí mật; việc nguy hiểm khác thì hỏi người dùng."""
    out: dict[str, list] = {}
    if role == "leader":  # leader không dùng hook chung; chỉ có hook chặn đọc bí mật khai báo riêng trong leader.md
        return {e: list(i) for e, i in with_hooks_dir(load(role)["hooks"]).items()}
    for src in (common_hooks(), load(role)["hooks"]):
        for event, items in with_hooks_dir(src).items():
            out.setdefault(event, []).extend(items)
    return out


def build_plugin(role: str, dest: Path) -> Path:
    """Thư mục plugin riêng của thành viên: chỉ chứa skill và subagent của vai trò (liên kết về .claude)."""
    spec = load(role)
    dest.mkdir(parents=True, exist_ok=True)
    (dest / ".claude-plugin").mkdir(exist_ok=True)
    (dest / ".claude-plugin" / "plugin.json").write_text(
        json.dumps({"name": f"role-{role}", "version": "1.0.0", "description": spec["description"]}, ensure_ascii=False))
    for kind, names, base, suffix in (("skills", dict.fromkeys(common_skills() + spec["skills"]), SKILLS, ""),
                                      ("agents", spec["subagents"], AGENTS, ".md")):
        folder = dest / kind
        folder.mkdir(exist_ok=True)
        for name in names:
            link, target = folder / (name + suffix), base / (name + suffix)
            if target.exists() and not link.exists():
                link.symlink_to(target)
    return dest
