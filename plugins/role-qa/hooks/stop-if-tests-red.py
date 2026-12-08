"""stop-if-tests-red: Stop. Khi Claude định dừng, chạy các test đã đổi; còn đỏ thì bắt làm tiếp."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def main():
    g.read_event()
    root = g.CTX["root"]
    if g.stop_requested(root):
        g.allow()
    tests = [f for f in g.changed_files(root) if g.is_test_file(f) and (Path(root) / f).is_file()]
    failures = g.run_test_files(root, tests)
    if failures:
        g.deny("chưa được dừng, còn test đỏ trong các file đã đổi:\n" + "\n".join(failures), count=False)
    g.allow()


main()
