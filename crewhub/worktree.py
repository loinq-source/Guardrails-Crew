"""Mỗi thành viên làm việc trong một git worktree riêng, trên nhánh riêng, nằm trong <dự án>/.crewhub/worktrees."""
from __future__ import annotations

import subprocess
from pathlib import Path


def git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    # core.hooksPath rỗng: hook git của người dùng không chạy thay mặt thành viên.
    r = subprocess.run(["git", "-c", "core.hooksPath=/dev/null", *args], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {(r.stderr or r.stdout).strip()}")
    return r


def check_repo(project: Path) -> None:
    if git(project, "rev-parse", "--git-dir", check=False).returncode != 0:
        raise RuntimeError(f"{project} không phải git repo")
    if git(project, "rev-parse", "HEAD", check=False).returncode != 0:
        raise RuntimeError("repo chưa có commit nào; hãy commit một lần trước khi chạy đội")


def ensure_ignored(project: Path) -> None:
    exclude = Path(git(project, "rev-parse", "--git-path", "info/exclude").stdout.strip())
    if not exclude.is_absolute():
        exclude = project / exclude
    exclude.parent.mkdir(parents=True, exist_ok=True)
    cur = exclude.read_text() if exclude.exists() else ""
    if ".crewhub/" not in cur.split():
        exclude.write_text(cur + ("" if cur.endswith("\n") or not cur else "\n") + ".crewhub/\n")


def branch_name(run: str, role: str) -> str:
    return f"crew/{run}/{role}"


def ensure_worktree(project: Path, run: str, role: str, base: str = "HEAD") -> tuple[Path, str]:
    path = project / ".crewhub" / "worktrees" / run / role / "work"  # tên thư mục không trùng tên vai trò
    branch = branch_name(run, role)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        git(project, "worktree", "add", "-b", branch, str(path), base)
    return path, branch


def commit_all(path: Path, role: str, message: str) -> str | None:
    """Commit mọi thay đổi trong worktree của thành viên; trả về sha, hoặc None nếu không có gì để commit."""
    git(path, "add", "-A")
    if not git(path, "status", "--porcelain").stdout.strip():
        return None
    who = ["-c", f"user.name=crew-{role}", "-c", f"user.email={role}@crewhub.local"]
    git(path, *who, "commit", "-m", message)
    return git(path, "rev-parse", "--short", "HEAD").stdout.strip()


def changed_files(path: Path, base: str) -> list[str]:
    out = git(path, "diff", "--name-only", f"{base}...HEAD", check=False).stdout
    return [l for l in out.splitlines() if l]


def merge(path: Path, branch: str, message: str) -> tuple[bool, str]:
    r = git(path, "-c", "user.name=crew-leader", "-c", "user.email=leader@crewhub.local", "merge", "--no-ff", "-m",
            message, branch, check=False)
    if r.returncode == 0:
        return True, (r.stdout or "").strip()
    git(path, "merge", "--abort", check=False)
    return False, (r.stdout + r.stderr).strip()


def remove_all(project: Path, run: str) -> None:
    root = project / ".crewhub" / "worktrees" / run
    if root.exists():
        for d in root.iterdir():
            git(project, "worktree", "remove", "--force", str(d / "work"), check=False)
    git(project, "worktree", "prune", check=False)
