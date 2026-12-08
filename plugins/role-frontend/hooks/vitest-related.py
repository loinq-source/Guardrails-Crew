"""vitest-related: PostToolUse. Chạy test liên quan tới file frontend vừa sửa."""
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
    files = [str(Path(root, r).relative_to(cwd)) for r in g.edited_files(ev, root) if r.endswith(EXTS) and g.under(r, fe)]
    if files:
        code, out = g.run_tool(g.tool_cmd("vitest", ["npx", "--no-install", "vitest", "related", "--run"]) + files, cwd)
        if code != 0:
            g.deny("test liên quan tới file vừa sửa không đạt:\n" + out, count=False)
    g.allow()


main()
