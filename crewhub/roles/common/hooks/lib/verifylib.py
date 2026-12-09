"""verifylib: bộ kiểm tra dùng chung cho hook verify-before-commit và skill /verify."""
from __future__ import annotations

import shutil
from pathlib import Path

import guardlib as g

DEFAULT_VERIFY = {
    "backend_lint": [["ruff", "check", "{backend}"], ["ruff", "format", "--check", "{backend}"]],
    "backend_test": [["python3", "-m", "pytest", "-q", "{backend}"]],
    "frontend_lint": [["npm", "--prefix", "{frontend}", "run", "lint", "--if-present"]],
    "frontend_test": [["npm", "--prefix", "{frontend}", "test", "--if-present"]],
    "workflow_lint": [["actionlint"], ["zizmor", "--offline", ".github/workflows"]],
}


def layout(cfg: dict) -> dict:
    return {"backend": "backend", "frontend": "frontend", **(cfg.get("layout") or {})}


def commands(cfg: dict, key: str) -> list[list[str]]:
    lay = layout(cfg)
    spec = (cfg.get("verify") or {}).get(key, DEFAULT_VERIFY[key])
    out = []
    for cmd in spec:
        if isinstance(cmd, str):
            import shlex
            cmd = shlex.split(cmd)
        out.append([part.format(**lay) for part in cmd])
    return out


def areas(changed: list[str], cfg: dict) -> dict:
    lay = layout(cfg)
    return {
        "backend": any(f.startswith(lay["backend"].rstrip("/") + "/") for f in changed),
        "frontend": any(f.startswith(lay["frontend"].rstrip("/") + "/") for f in changed),
        "workflow": any(f.startswith(".github/workflows/") and f.endswith((".yml", ".yaml")) for f in changed),
    }


def gitleaks(root: str, files: list[str]) -> tuple[bool, str]:
    """(đạt, ghi chú). Gitleaks là bước bắt buộc của cổng: chưa cài thì không đạt, không có đường thay thế."""
    base = g.tool_cmd("gitleaks", ["gitleaks"])
    if shutil.which(base[0]) is None and not Path(base[0]).is_absolute():
        return False, "chưa cài gitleaks (bắt buộc cho cổng kiểm tra); nhờ leader cài trên máy/image agent"
    for f in files:
        path = Path(root) / f
        if not path.is_file():
            continue
        code, out = g.run_tool(base + ["dir", "--no-banner", "--redact", str(path)], root, 120)
        if "unknown command" in out.lower():
            code, out = g.run_tool(base + ["detect", "--no-git", "--no-banner", "--redact", "--source", str(path)], root, 120)
        if code == 1:
            return False, f"gitleaks phát hiện secret trong {f}"
        if code != 0:
            return False, f"gitleaks lỗi khi quét {f} (exit {code}): {out[-200:]}"
    return True, ""


def run_checks(root: str, changed: list[str], cfg: dict | None = None, *, include_semgrep: bool = False) -> list[str]:
    """Chạy các bước kiểm tra theo thứ tự của cổng. Trả về danh sách lỗi (rỗng nghĩa là đạt)."""
    cfg = cfg if cfg is not None else g.load_config(root)
    failures: list[str] = []
    # 4. secret
    for f in changed:
        path = Path(root) / f
        if path.is_file() and path.stat().st_size <= 2_000_000:
            for kind, line in g.scan_secrets(path.read_text(encoding="utf-8", errors="replace")):
                failures.append(f"secret trong {f}:{line} ({kind})")
    ok, note = gitleaks(root, changed)
    if not ok:
        failures.append(note)
    a = areas(changed, cfg)
    steps = []
    if a["backend"]:
        steps += [("backend lint", c) for c in commands(cfg, "backend_lint")]
        steps += [("backend test", c) for c in commands(cfg, "backend_test")]
    if a["frontend"]:
        steps += [("frontend lint", c) for c in commands(cfg, "frontend_lint")]
        steps += [("frontend test", c) for c in commands(cfg, "frontend_test")]
    if a["workflow"]:
        steps += [("workflow", c) for c in commands(cfg, "workflow_lint")]
    if include_semgrep:
        for name in (".semgrep.yml", "semgrep.yml", ".semgrep"):
            if (Path(root) / name).exists():
                steps.append(("semgrep", ["semgrep", "scan", "--config", name, "--error", "--quiet"]))
                break
    for label, cmd in steps:
        code, out = g.run_tool(cmd, root)
        if code != 0:
            failures.append(f"{label} không đạt ({' '.join(cmd)}):\n{out}")
    return failures
