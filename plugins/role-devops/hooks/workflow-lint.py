"""workflow-lint: PostToolUse. Sau khi sửa workflow GitHub Actions, chạy actionlint và zizmor."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    ev = g.read_event()
    root = g.CTX["root"]
    errors = []
    for rel in g.edited_files(ev, root):
        if not (rel.startswith(".github/workflows/") and rel.endswith((".yml", ".yaml"))):
            continue
        for name, cmd in (("actionlint", g.tool_cmd("actionlint", ["actionlint"]) + [rel]),
                          ("zizmor", g.tool_cmd("zizmor", ["zizmor", "--offline"]) + [rel])):
            code, out = g.run_tool(cmd, root)
            if code != 0:
                errors.append(f"{name} {rel}:\n{out}")
    if errors:
        g.deny("workflow còn lỗi, hãy sửa:\n" + "\n".join(errors), count=False)
    g.allow()


main()
