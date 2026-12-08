"""mobile-lint: PostToolUse. Sau khi sửa file Swift hoặc Kotlin, chạy lint."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    ev = g.read_event()
    root = g.CTX["root"]
    mb = g.layout_dir(root, "mobile")
    errors = []
    for rel in g.edited_files(ev, root):
        if not g.under(rel, mb):
            continue
        if rel.endswith(".swift"):
            cmd = g.tool_cmd("swiftlint", ["swiftlint"]) + ["lint", "--quiet", "--strict", rel]
        elif rel.endswith((".kt", ".kts")):
            cmd = g.tool_cmd("ktlint", ["ktlint"]) + [rel]
        else:
            continue
        code, out = g.run_tool(cmd, root)
        if code != 0:
            errors.append(f"{rel}:\n{out}")
    if errors:
        g.deny("lint mobile còn lỗi, hãy sửa:\n" + "\n".join(errors), count=False)
    g.allow()


main()
