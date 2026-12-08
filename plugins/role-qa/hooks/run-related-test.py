"""run-related-test: PostToolUse. Sau khi sửa file test, chạy đúng file test vừa sửa."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    ev = g.read_event()
    root = g.CTX["root"]
    tests = [r for r in g.edited_files(ev, root) if g.is_test_file(r) and (Path(root) / r).is_file()]
    failures = g.run_test_files(root, tests)
    if failures:
        g.deny("test vừa sửa không đạt:\n" + "\n".join(failures), count=False)
    g.allow()


main()
