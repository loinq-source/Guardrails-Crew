"""Bộ nhớ của đội: file markdown nằm trong <dự án>/.crewhub/memory/, sống qua các lần chạy.

Hệ thống tự ghi yêu cầu của người dùng và báo cáo của leader; leader ghi thêm quyết định, việc còn dở bằng công cụ `remember`.
Lần chạy sau, leader được nạp phần mới nhất để nói tiếp "lần trước mình làm gì".
"""
from __future__ import annotations

import time
from pathlib import Path

FILE = "team-memory.md"
KEEP = 6000  # số ký tự mới nhất nạp cho leader


def path_for(project: Path) -> Path:
    return project / ".crewhub" / "memory" / FILE


def ensure(project: Path) -> Path:
    """Tạo sẵn thư mục và file bộ nhớ để người dùng thấy và đọc được."""
    p = path_for(project)
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        p.write_text("# Bộ nhớ của đội\n\nMỗi dòng: thời gian, loại (yêu cầu, leader báo, ghi nhớ), nội dung. Leader đọc file này khi bắt đầu lần chạy mới.\n\n", encoding="utf-8")
    return p


def read(project: Path) -> str:
    p = path_for(project)
    text = p.read_text(encoding="utf-8") if p.is_file() else ""
    text = text.partition("\n\n")[2] if text.startswith("# ") else text  # bỏ tiêu đề
    if len(text) > KEEP:
        text = "…" + text[-KEEP:].partition("\n")[2]
    return text.strip()


def append(project: Path, kind: str, text: str, run: str = "") -> None:
    text = " ".join(str(text).split())[:600]
    if not text:
        return
    p = path_for(project)
    p.parent.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y-%m-%d %H:%M")
    with p.open("a", encoding="utf-8") as f:
        f.write(f"- {stamp} [{kind}]{' (' + run + ')' if run else ''} {text}\n")
