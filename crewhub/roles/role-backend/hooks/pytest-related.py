"""pytest-related: PostToolUse. Sau khi sửa code backend, chạy test của đúng module đó."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def related_tests(root, rel):
    if g.is_test_file(rel):
        return [rel]
    stem = Path(rel).stem
    base = Path(root) / g.layout_dir(root, "backend")
    found = []
    for pattern in (f"test_{stem}.py", f"{stem}_test.py"):
        found += [str(p.relative_to(root)) for p in base.rglob(pattern)]
    return sorted(set(found))


def main():
    ev = g.read_event()
    root = g.CTX["root"]
    be = g.layout_dir(root, "backend")
    tests = []
    for rel in g.edited_files(ev, root):
        if rel.endswith(".py") and g.under(rel, be):
            tests += related_tests(root, rel)
    tests = sorted(set(tests))
    if tests:
        code, out = g.run_tool(g.tool_cmd("pytest", ["python3", "-m", "pytest", "-q"]) + tests, root)
        if code != 0:
            g.deny("test của module vừa sửa không đạt, hãy sửa:\n" + out, count=False)
    g.allow()


main()
