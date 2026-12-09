"""integrity-check: SessionStart. So dấu vân tay bộ hook (managed và bản chép trong project) với bản đã duyệt."""
import hashlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def managed_dir():
    if os.environ.get("GUARDRAILS_MANAGED_DIR"):
        return Path(os.environ["GUARDRAILS_MANAGED_DIR"])
    return Path("/Library/Application Support/ClaudeCode" if sys.platform == "darwin" else "/etc/claude-code")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_manifest(base, manifest_name, fingerprint_name=None):
    manifest = base / manifest_name
    if not manifest.is_file():
        return [f"thiếu {manifest}"]
    errors = []
    text = manifest.read_text()
    for line in text.splitlines():
        digest, _, rel = line.partition("  ")
        if not rel or not (base / rel).is_file() or sha(base / rel) != digest:
            errors.append(f"sai hoặc mất: {rel}")
    if fingerprint_name:
        fp = base / fingerprint_name
        if not fp.is_file() or fp.read_text().strip() != hashlib.sha256(text.encode()).hexdigest():
            errors.append("dấu vân tay không khớp bản đã duyệt")
    return errors


def main():
    g.read_event()
    root = Path(g.CTX["root"])
    errors = []
    mdir = managed_dir()
    if mdir.exists():
        errors += [f"managed: {e}" for e in verify_manifest(mdir, "MANIFEST.sha256", "FINGERPRINT")]
    elif g.is_auto():
        errors.append(f"managed: thiếu thư mục {mdir} (chưa chạy install-managed)")
    crew = root / ".claude" / "crew"
    if crew.exists():
        errors += [f"project: {e}" for e in verify_manifest(crew, "MANIFEST.sha256")]
        lock = root / ".claude" / "crew.lock.json"
        approved = json.loads(lock.read_text()).get("approved_fingerprint") if lock.is_file() else None
        if approved and (crew / "MANIFEST.sha256").is_file():
            if hashlib.sha256((crew / "MANIFEST.sha256").read_bytes()).hexdigest() != approved:
                errors.append("project: bộ hook khác bản đã duyệt trong crew.lock.json")
    if errors:
        msg = "kiểm tra toàn vẹn bộ hook không đạt: " + "; ".join(errors[:6])
        g.audit("integrity-failed", detail=msg)
        g.notify("integrity-failed", msg)
        g.halt(msg)
        sys.stderr.write("[guardrails] " + msg + "\n")
        sys.exit(2 if g.is_auto() else 0)
    g.allow()


main()
