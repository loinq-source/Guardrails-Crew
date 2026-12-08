"""require-sha-pin: PreToolUse. Chặn sửa workflow nếu có action không khoá theo commit SHA."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402

USES = re.compile(r"^\s*-?\s*uses:\s*(\S+)", re.M)
PINNED = re.compile(r"^[\w.-]+/[\w./-]+@[0-9a-f]{40}$")
DOCKER_PINNED = re.compile(r"^docker://\S+@sha256:[0-9a-f]{64}$")


def new_text(ti):
    parts = [ti.get("content"), ti.get("new_string")]
    parts += [e.get("new_string") for e in ti.get("edits") or [] if isinstance(e, dict)]
    return "\n".join(p for p in parts if isinstance(p, str))


def main():
    ev = g.read_event()
    root = g.CTX["root"]
    ti = ev.get("tool_input") or {}
    targets = [r for r in g.edited_files(ev, root) if re.match(r"^\.github/(workflows|actions)/.+\.ya?ml$", r)]
    if not targets:
        g.allow()
    bad = []
    for m in USES.finditer(new_text(ti)):
        ref = m.group(1).strip("\"\x27").split("#")[0]
        if ref.startswith("./") or PINNED.match(ref) or DOCKER_PINNED.match(ref):
            continue
        bad.append(ref)
    if bad:
        g.deny("action phải khoá theo commit SHA 40 ký tự (owner/repo@<sha>), không dùng tag hay nhánh: " + ", ".join(bad))
    g.allow()


main()
