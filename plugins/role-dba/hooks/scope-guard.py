"""scope-guard: PreToolUse. Chỉ cho ghi trong vùng ghi của role (scope.json), chặn lệnh bị cấm của role."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402

g.scope_guard_main("default")
