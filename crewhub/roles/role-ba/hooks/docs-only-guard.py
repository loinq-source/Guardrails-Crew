#!/usr/bin/env python3
"""docs-only-guard: như readonly-guard, nhưng còn chặn ghi file có đuôi code (deny_ext trong scope.json)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib  # noqa: E402

guardlib.scope_guard_main("docs-only")
