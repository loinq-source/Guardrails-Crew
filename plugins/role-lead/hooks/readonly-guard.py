#!/usr/bin/env python3
"""readonly-guard: chỉ cho ghi trong vùng `write` của scope.json (ở gốc plugin); mọi thứ khác bị chặn.

Dùng chung cho role chỉ ghi vào một thư mục (pm, cs, ux, da...). Chạy ở PreToolUse.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib  # noqa: E402

guardlib.scope_guard_main("readonly")
