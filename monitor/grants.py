"""Vùng ghi do thành viên 'coordinator' cấp thêm cho các thành viên khác trong một lần chạy.

Lưu ở <dự án>/.crewhub/runs/<lần-chạy>/grants.json (nằm ngoài worktree của mọi thành viên). Hook scope-guard đọc file này
mỗi lần kiểm tra, nên quyền có hiệu lực ngay và hết khi sang lần chạy mới. Chỉ mở rộng vùng GHI của vai trò; các hook bảo vệ
chung (file nhạy cảm, đường dẫn ngoài dự án, lệnh phá huỷ, cấu hình agent) không đi qua đây và không thể nới.
"""
from __future__ import annotations

import json
import os
import threading
from pathlib import Path

PROTECTED = {".git", ".claude", ".crewhub", ".ssh", ".aws", ".kube", ".gnupg", ".terraform", "node_modules"}
PROTECTED_SUFFIX = (".pem", ".key", ".p12", ".pfx", ".jks", ".keystore", ".tfstate", ".tfvars")
_lock = threading.Lock()


def clean(path: str, worktree: Path | None = None) -> str:
    """Chuẩn hoá thành glob tương đối so với gốc dự án. ValueError nếu không được phép cấp."""
    p = str(path or "").strip().replace("\\", "/")
    if worktree is not None and p.startswith(str(worktree).rstrip("/") + "/"):
        p = p[len(str(worktree).rstrip("/")) + 1:]
    if not p or len(p) > 200 or "\0" in p or p.startswith(("/", "~")):
        raise ValueError("đường dẫn phải là đường dẫn tương đối trong dự án")
    parts = [x for x in p.split("/") if x not in ("", ".")]
    if not parts or ".." in parts:
        raise ValueError("đường dẫn không hợp lệ")
    if any(c in parts[0] for c in "*?["):
        raise ValueError("phải nêu rõ thư mục hoặc file cụ thể, không cấp quyền cả dự án")
    for seg in parts:
        if seg in PROTECTED or seg.startswith(".env") or seg.lower().endswith(PROTECTED_SUFFIX) or "secret" in seg.lower():
            raise ValueError(f"'{seg}' thuộc vùng được bảo vệ, không thể cấp quyền ghi")
    return "/".join(parts)


def load(path: Path) -> dict[str, dict[str, list[str]]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def add(path: Path, role: str, glob: str) -> None:
    with _lock:
        data = load(path)
        cur = data.setdefault(role, {}).setdefault("write", [])
        if glob not in cur:
            cur.append(glob)
        _save(path, data)


def remove(path: Path, role: str, glob: str) -> bool:
    with _lock:
        data = load(path)
        cur = data.get(role, {}).get("write", [])
        if glob not in cur:
            return False
        cur.remove(glob)
        _save(path, data)
        return True


def listing(path: Path) -> list[dict]:
    return [{"role": r, "glob": g} for r, v in load(path).items() for g in v.get("write", [])]
