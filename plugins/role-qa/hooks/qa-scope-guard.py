"""qa-scope-guard: PreToolUse. QA chỉ được ghi file test, chặn mọi file code khác."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402

g.scope_guard_main("qa")
