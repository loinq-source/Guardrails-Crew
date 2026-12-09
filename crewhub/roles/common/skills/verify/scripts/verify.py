#!/usr/bin/env python3
"""Chạy đúng bộ kiểm tra như CI: Gitleaks, Ruff, actionlint, zizmor, Semgrep (+ test, lint frontend).

Dùng: verify.py [--all]   (mặc định chỉ xét file đã đổi so với HEAD)
"""
import os
import subprocess
import sys
from pathlib import Path

HOOKS = Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parents[2]) / "hooks"
sys.path.insert(0, str(HOOKS / "lib"))
import guardlib as g  # noqa: E402
import verifylib as v  # noqa: E402


def main():
    root = os.environ.get("CLAUDE_PROJECT_DIR") or subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip() or os.getcwd()
    g.CTX["root"] = root
    if "--all" in sys.argv:
        files = [f for f in g.git(root, "ls-files", "-z").stdout.split("\0") if f]
    else:
        files = g.changed_files(root)
    print(f"verify: {len(files)} file được xét")
    failures = v.run_checks(root, files, include_semgrep=True)
    if failures:
        print("KHÔNG ĐẠT:\n- " + "\n- ".join(failures))
        sys.exit(1)
    print("ĐẠT: mọi bước kiểm tra đều xanh")


main()
