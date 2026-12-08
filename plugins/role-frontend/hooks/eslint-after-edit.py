"""eslint-after-edit: PostToolUse. Sau khi sửa file TypeScript/JavaScript của frontend, tự lint và format."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402

EXTS = (".ts", ".tsx", ".js", ".jsx", ".mjs")


def main():
    ev = g.read_event()
    root = g.CTX["root"]
    fe = g.layout_dir(root, "frontend")
    cwd = str(Path(root) / fe)
    errors = []
    for rel in g.edited_files(ev, root):
        if rel.endswith(EXTS) and g.under(rel, fe):
            sub = str(Path(root, rel).relative_to(cwd))
            code, out = g.run_tool(g.tool_cmd("eslint", ["npx", "--no-install", "eslint", "--fix"]) + [sub], cwd)
            if code != 0:
                errors.append(f"{rel}:\n{out}")
    if errors:
        g.deny("eslint còn lỗi, hãy sửa:\n" + "\n".join(errors), count=False)
    g.allow()


main()
