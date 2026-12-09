"""block-prod-cmd: PreToolUse (Bash). Chặn mọi lệnh triển khai hoặc xoá trên môi trường prod."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402

UNCONDITIONAL = [
    (r"^(terraform|tofu)\s+(.*\s)?(apply|destroy)\b", "áp dụng/huỷ hạ tầng"),
    (r"^pulumi\s+(up|destroy)\b", "áp dụng/huỷ hạ tầng"),
    (r"^kubectl\s+(.*\s)?delete\b", "xoá tài nguyên Kubernetes"),
    (r"^helm\s+(.*\s)?(uninstall|delete)\b", "gỡ release Helm"),
]
PROD_WORD = re.compile(r"(?<![A-Za-z0-9])(prod|prd|production|live)(?![A-Za-z0-9])", re.I)
PROD_VERB = re.compile(r"\b(apply|deploy|delete|destroy|rm|remove|rollout|scale|patch|replace|edit|push|release|"
                       r"migrate|drop|upgrade|install|uninstall|rollback|terminate|run|promote|exec|cp)\b", re.I)


def problem(seg):
    words, _ = g.strip_wrappers(g.words_of(seg))
    text = " ".join(words)
    for pattern, label in UNCONDITIONAL:
        if re.search(pattern, text):
            return f"cấm {label}"
    if PROD_WORD.search(text) and PROD_VERB.search(text) and words and words[0] not in ("git", "echo", "ls", "cat", "grep", "diff"):
        return "cấm lệnh triển khai/xoá trên môi trường prod"
    return None


def main():
    ev = g.read_event()
    if ev.get("tool_name") != "Bash":
        g.allow()
    for seg in g.split_segments((ev.get("tool_input") or {}).get("command", "")):
        why = problem(seg)
        if why:
            g.deny(f"{why}: {seg[:80]}. Leader làm việc này, ghi đề xuất vào QUESTIONS.md")
    g.allow()


main()
