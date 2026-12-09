"""verify-before-commit: PreToolUse (Bash). Cổng kiểm tra trước mỗi lần `git commit`.

Thứ tự: (1) không bỏ qua kiểm tra, (2) không commit trên nhánh chính, (3) có file được chọn và không file nào
nhạy cảm, (4) secret, (5) backend, (6) frontend, (7) workflow. Một bước không đạt là chặn.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402
import verifylib as v  # noqa: E402


def git_segments(cmd):
    out = []
    for seg in g.split_segments(cmd):
        words, assigns = g.strip_wrappers(g.words_of(seg))
        parts = g.git_parts(words)
        if parts:
            out.append((parts[0], parts[1], parts[2], assigns))
    return out


def planned_files(root, segs):
    files = set()
    commits = [s for s in segs if s[1] == "commit"]
    cached = g.git(root, "diff", "--cached", "--name-only", "-z").stdout.split("\0")
    files.update(p for p in cached if p)
    if any(g.commit_all_flag(s[2]) for s in commits):
        files.update(p for p in g.git(root, "diff", "--name-only", "-z").stdout.split("\0") if p)
    for _, sub, args, _ in segs:
        if sub != "add":
            continue
        paths = [a for a in args if not a.startswith("-")]
        flags = [a for a in args if a.startswith("-")]
        if paths in ([], ["."]) or any(f in ("-A", "--all", "-u", "--update") for f in flags):
            res = g.git(root, "ls-files", "-m", "-o", "--exclude-standard", "-z")
        else:
            res = g.git(root, "ls-files", "-m", "-o", "--exclude-standard", "-z", "--", *paths)
        files.update(p for p in res.stdout.split("\0") if p)
        if paths:
            files.update(p for p in paths if p != "." and (Path(root) / p).is_file())
    return sorted(files)


def main():
    ev = g.read_event()
    if ev.get("tool_name") != "Bash":
        g.allow()
    root = g.CTX["root"]
    cmd = (ev.get("tool_input") or {}).get("command", "")
    segs = git_segments(cmd)
    commits = [s for s in segs if s[1] == "commit"]
    if not commits:
        g.allow()

    # 1. không bỏ qua kiểm tra
    for gopts, _, args, assigns in commits:
        if g.commit_no_verify(args):
            g.deny("cấm commit bỏ qua kiểm tra (--no-verify / -n)")
        if any("hookspath" in o.lower() for o in gopts) or any(
                a.split("=")[0] in ("SKIP", "HUSKY", "PRE_COMMIT_ALLOW_NO_CONFIG") for a in assigns):
            g.deny("cấm vô hiệu hoá hook commit (core.hooksPath, SKIP, HUSKY)", incident=True)

    # 2. không commit trên nhánh chính
    branch = g.current_branch(root)
    if branch and g.is_protected_branch(branch, root):
        g.deny(f"không được commit trên nhánh {branch}; tạo nhánh agent/<tên-việc> trong worktree riêng")
    if g.is_auto() and branch and not branch.startswith("agent/"):
        g.deny(f"agent tự động chỉ được commit trên nhánh agent/* (đang ở {branch})")

    # 3. file được chọn, không file nhạy cảm
    files = planned_files(root, segs)
    if not files and not any("--amend" in c[2] for c in commits):
        g.deny("không có file nào được chọn để commit; dùng git add đúng file liên quan")
    bad = [f for f in files if g.is_sensitive_path(f) or g.is_env_file(f)]
    if bad:
        g.deny("không được commit file nhạy cảm: " + ", ".join(bad[:5]))

    # 4-7. secret, backend, frontend, workflow
    failures = v.run_checks(root, files)
    if failures:
        g.deny("commit bị chặn, sửa các lỗi sau rồi thử lại:\n- " + "\n- ".join(failures))
    g.reset_blocks()
    g.allow()


main()
