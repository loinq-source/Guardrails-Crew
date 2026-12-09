"""ruff-after-edit: PostToolUse. Sau khi sửa file Python của backend, tự lint và format; còn lỗi thì báo để Claude sửa."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    ev = g.read_event()
    root = g.CTX["root"]
    be = g.layout_dir(root, "backend")
    errors = []
    for rel in g.edited_files(ev, root):
        if not (rel.endswith(".py") and g.under(rel, be)):
            continue
        ruff = g.tool_cmd("ruff", ["ruff"])
        g.run_tool(ruff + ["check", "--fix", "--quiet", rel], root)
        g.run_tool(ruff + ["format", "--quiet", rel], root)
        code, out = g.run_tool(ruff + ["check", rel], root)
        if code != 0:
            errors.append(f"{rel}:\n{out}")
    if errors:
        g.deny("ruff còn lỗi, hãy sửa:\n" + "\n".join(errors), count=False)
    g.allow()


main()
