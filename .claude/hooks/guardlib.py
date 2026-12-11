"""guardlib: thư viện dùng chung cho mọi hook của guardrails-crew (chỉ dùng stdlib).

Nguyên tắc:
- Hook chỉ có hai kết quả: cho qua (exit 0) hoặc chặn (exit 2, lý do ghi ra stderr).
- Mọi lỗi bất ngờ đều dẫn tới chặn ("lỗi thì chặn"); lớp bọc `|| exit 2` trong hooks.json
  bảo đảm việc script bị xoá hoặc hỏng cũng không mở được cửa.
- Không có nhánh "hỏi người dùng": việc cần quyết định đi vào QUESTIONS.md cho leader.

File này là bản gốc duy nhất: `scripts/dev/build-roles.py` chép nó vào hooks/lib/ của từng plugin.
"""
from __future__ import annotations

import fnmatch
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

VERSION = "1.0.0"
CTX: dict = {"root": None, "tool": None, "session": None}

WRITE_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
READ_TOOLS = ("Read", "Glob", "Grep", "NotebookRead")
ALWAYS_WRITABLE = ("QUESTIONS.md", "TASKS.md")
DEFAULT_PROTECTED_BRANCHES = ("main", "master", "release", "develop")


# --------------------------------------------------------------------------- sự kiện / trạng thái

def is_auto() -> bool:
    return os.environ.get("GUARDRAILS_AUTO") == "1"


def full_access() -> bool:
    """Người dùng đã chấp nhận rủi ro: agent được đọc/ghi ngoài project như người dùng máy.
    File nhạy cảm, lệnh phá huỷ, merge và push nhánh bảo vệ vẫn bị chặn."""
    return os.environ.get("CREW_FULL_ACCESS") == "1"


def project_root(event: dict | None = None) -> str:
    base = os.environ.get("CREW_WORKTREE") or os.environ.get("CLAUDE_PROJECT_DIR") or (event or {}).get("cwd") or os.getcwd()
    return os.path.realpath(base)


def state_dir(root: str | None = None) -> Path:
    override = os.environ.get("GUARDRAILS_STATE_DIR")
    path = Path(override) if override else Path(root or CTX["root"] or project_root()) / ".claude" / "crew-state"
    path.mkdir(parents=True, exist_ok=True)
    return path


def read_event() -> dict:
    raw = sys.stdin.read()
    try:
        event = json.loads(raw) if raw.strip() else {}
    except ValueError as exc:
        deny(f"không đọc được dữ liệu sự kiện ({exc}); chặn theo nguyên tắc lỗi thì chặn", count=False)
    if not isinstance(event, dict):
        deny("dữ liệu sự kiện không phải đối tượng JSON; chặn", count=False)
    CTX["root"] = project_root(event)
    CTX["tool"] = event.get("tool_name")
    CTX["session"] = event.get("session_id")
    return event


def hook_name() -> str:
    return Path(sys.argv[0]).stem


def audit(kind: str, **fields) -> bool:
    entry = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "event": kind, "hook": hook_name(),
             "session": CTX.get("session"), "tool": CTX.get("tool")}
    for key, value in fields.items():
        entry[key] = mask_secrets(value) if isinstance(value, str) else value
    try:
        with open(state_dir() / "audit.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return True
    except OSError:
        return False


def notify(kind: str, message: str) -> None:
    """Báo leader: luôn ghi file; gửi webhook (Slack) nếu có cấu hình. Không bao giờ làm hỏng hook."""
    message = mask_secrets(message)
    try:
        with open(state_dir() / "notifications.log", "a", encoding="utf-8") as fh:
            fh.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')}\t{kind}\t{message}\n")
    except OSError:
        pass
    url = os.environ.get("GUARDRAILS_NOTIFY_WEBHOOK")
    if url and url.startswith("https://"):
        try:
            body = json.dumps({"text": f"[guardrails-crew] {kind}: {message}"}).encode()
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=3).read()  # noqa: S310 (https đã kiểm tra)
        except Exception:  # noqa: BLE001
            pass


def halt_file() -> Path:
    return state_dir() / "halt"


def is_halted() -> bool:
    return halt_file().exists()


def halt(reason: str) -> None:
    """Dừng hẳn agent tự động: mọi lời gọi công cụ sau đó đều bị guard từ chối."""
    if not is_auto():
        return
    try:
        halt_file().write_text(reason + "\n", encoding="utf-8")
    except OSError:
        pass
    notify("halt", reason)


def max_blocks() -> int:
    try:
        return int(os.environ.get("GUARDRAILS_MAX_BLOCKS") or load_config().get("max_consecutive_blocks", 5))
    except (TypeError, ValueError):
        return 5


def _blocks_file() -> Path:
    return state_dir() / "blocks.json"


def _bump_blocks(reason: str) -> None:
    try:
        data = json.loads(_blocks_file().read_text())
    except (OSError, ValueError):
        data = {"consecutive": 0}
    data["consecutive"] = int(data.get("consecutive", 0)) + 1
    try:
        _blocks_file().write_text(json.dumps(data))
    except OSError:
        return
    # Trong Crew Hub bị chặn nhiều lần chỉ báo lỗi, không dừng hẳn: dừng hẳn làm thành viên đứng im đến hết lần chạy.
    if is_auto() and not os.environ.get("CREW_HUB") and data["consecutive"] >= max_blocks():
        halt(f"bị chặn liên tiếp {data['consecutive']} lần; lần cuối: {reason}")


def reset_blocks() -> None:
    try:
        if _blocks_file().exists():
            _blocks_file().write_text(json.dumps({"consecutive": 0}))
    except OSError:
        pass


def deny(msg: str, *, incident: bool = False, count: bool = True) -> None:
    audit("blocked", reason=msg, incident=incident)
    if incident:
        notify("incident", msg)
        halt(f"sự cố: {msg}")
    elif count:
        _bump_blocks(msg)
    sys.stderr.write(f"[guardrails] {msg}\n")
    sys.exit(2)


def allow() -> None:
    sys.exit(0)


def load_config(root: str | None = None) -> dict:
    path = Path(root or CTX["root"] or project_root()) / ".claude" / "crew.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


# --------------------------------------------------------------------------- đường dẫn

SENSITIVE_PATTERNS = [
    r"(^|/)\.env(\.(?!(example|sample|template|dist)$)[^/]+)?$",
    r"(^|/)[^/]+\.env$",
    r"(^|/)\.(ssh|aws|kube|azure|gnupg)(/|$)",
    r"(^|/)\.config/gcloud(/|$)",
    r"(^|/)\.docker/config\.json$",
    r"\.tfstate(\.[^/]+)?$",
    r"(^|/)\.terraform(/|$)",
    r"\.tfvars(\.json)?$",
    r"(^|/)secrets?(/|$)",
    r"\.(pem|key|p12|pfx|jks|keystore|p8|crt|cer|mobileprovision)$",
    r"(^|/)id_(rsa|dsa|ecdsa|ed25519)(?!\.pub$)[^/]*$",
    r"(^|/)(\.netrc|\.pgpass|\.git-credentials|\.npmrc|\.pypirc)$",
    r"(^|/)credentials(\.json)?$",
    r"(^|/)service[-_]?account[^/]*\.json$",
    r"(^|/)proc/[^/]+/environ$",
    r"(^|/)Library/Keychains(/|$)",
    r"(^|/)\.config/(gh|op|rclone|stripe|doctl|heroku|hub|glab-cli)(/|$)",
    r"(^|/)\.(password-store|vault-token|boto|s3cfg|gem/credentials|bitcoin|electrum|ethereum/keystore)(/|$)?",
    r"(^|/)wallet\.dat$",
    r"(^|/)(Login Data|Cookies|Web Data|key[34]\.db|logins\.json|cookies\.sqlite|Local State)(-journal)?$",
    r"(^|/)Library/(Application Support|Cookies)/(Google/Chrome|Chromium|BraveSoftware|Microsoft Edge|Firefox|com\.apple\.Safari)(/|$)",
    r"(^|/)Library/Safari(/|$)",
]
SENSITIVE_RES = [re.compile(p, re.IGNORECASE) for p in SENSITIVE_PATTERNS]
SENSITIVE_GLOB_CANDIDATES = [".env", ".env.local", ".env.production", ".env.staging", ".env.development",
                             "app.env", "id_rsa", "id_ed25519", "secrets", "credentials", "credentials.json",
                             "server.pem", "server.key", "cert.p12", "cert.pfx", "terraform.tfstate",
                             "prod.tfvars", ".netrc", ".ssh", ".aws", ".kube", "release.keystore", "release.jks"]

PROTECTED_CONFIG_PATTERNS = [
    r"(^|/)\.claude(/|$)",
    r"(^|/)\.mcp\.json$",
    r"(^|/)\.git(/|$)",
    r"(^|/)\.githooks(/|$)",
    r"(^|/)\.pre-commit-config\.yaml$",
    r"(^|/)CODEOWNERS$",
    r"(^|/)Library/Application Support/ClaudeCode(/|$)",
    r"(^|/)etc/claude-code(/|$)",
    r"(^|/)managed-settings\.json$",
]
PROTECTED_RES = [re.compile(p) for p in PROTECTED_CONFIG_PATTERNS]
ENV_WRITE_RE = re.compile(r"(^|/)\.env([./][^/]*)?$|(^|/)[^/]+\.env$", re.IGNORECASE)


def norm(path: str) -> str:
    return path.replace("\\", "/")


def is_sensitive_path(path: str) -> bool:
    p = norm(path)
    return any(r.search(p) for r in SENSITIVE_RES)


def is_protected_path(path: str) -> bool:
    p = norm(path)
    return any(r.search(p) for r in PROTECTED_RES)


def is_env_file(path: str) -> bool:
    return bool(ENV_WRITE_RE.search(norm(path)))


def resolve(path: str, root: str, cwd: str | None = None) -> str:
    path = os.path.expanduser(path)
    if not os.path.isabs(path):
        path = os.path.join(cwd or root, path)
    return os.path.realpath(path)


def extra_allowed_roots() -> list[str]:
    roots = [os.path.realpath(os.path.expanduser("~/.claude/plugins"))]
    roots.append(os.path.realpath(str(Path(__file__).resolve().parent.parent)))  # .claude của Crew Hub: skill, agent, hook
    for item in filter(None, os.environ.get("GUARDRAILS_EXTRA_ALLOWED", "").split(os.pathsep)):
        roots.append(os.path.realpath(os.path.expanduser(item)))
    return roots


def within(path: str, base: str) -> bool:
    try:
        return os.path.commonpath([path, base]) == base
    except ValueError:
        return False


def inside_project(abs_path: str, root: str) -> bool:
    if full_access():
        return True
    return within(abs_path, root) or any(within(abs_path, extra) for extra in extra_allowed_roots())


def rel_to_root(abs_path: str, root: str) -> str | None:
    if not within(abs_path, root):
        return None
    return norm(os.path.relpath(abs_path, root))


def glob_to_re(pattern: str) -> re.Pattern:
    out, i = "", 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith("**/", i):
            out += "(?:.*/)?"
            i += 3
        elif pattern.startswith("**", i):
            out += ".*"
            i += 2
        elif c == "*":
            out += "[^/]*"
            i += 1
        elif c == "?":
            out += "[^/]"
            i += 1
        else:
            out += re.escape(c)
            i += 1
    return re.compile("^" + out + "$")


def glob_match(rel: str, pattern: str) -> bool:
    return bool(glob_to_re(pattern).match(rel))


def matches_any(rel: str, patterns) -> bool:
    return any(glob_match(rel, p) for p in patterns or [])


# --------------------------------------------------------------------------- secret / PII

SECRET_PATTERNS = [
    ("aws-access-key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("github-pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{50,}\b")),
    ("anthropic-key", re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}")),
    ("api-key-sk", re.compile(r"\bsk-[A-Za-z0-9]{32,}\b")),
    ("slack-token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("stripe-live-key", re.compile(r"\b[sr]k_live_[0-9A-Za-z]{20,}\b")),
    ("private-key", re.compile(r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
]
GENERIC_SECRET = re.compile(
    r"""(?i)\b(?:api[_-]?key|secret|token|passwd|password|private[_-]?key|access[_-]?key)\b\s*[:=]\s*["']([^"'\s]{12,})["']""")
PLACEHOLDER_HINTS = ("example", "changeme", "placeholder", "your", "xxxx", "dummy", "fake", "sample",
                     "<", ">", "${", "{{", "env", "redacted", "todo", "secret_here", "****")


def _is_placeholder(value: str) -> bool:
    low = value.lower()
    return any(h in low for h in PLACEHOLDER_HINTS) or len(set(value)) <= 3


def scan_secrets(text: str) -> list[tuple[str, int]]:
    """Trả về [(loại, số dòng)]; không bao giờ trả về giá trị secret."""
    found: list[tuple[str, int]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for name, rx in SECRET_PATTERNS:
            if rx.search(line):
                found.append((name, lineno))
        for m in GENERIC_SECRET.finditer(line):
            if not _is_placeholder(m.group(1)):
                found.append(("generic-secret-assignment", lineno))
    return found


def mask_secrets(text: str) -> str:
    for name, rx in SECRET_PATTERNS:
        text = rx.sub(f"[REDACTED:{name}]", text)
    return GENERIC_SECRET.sub(lambda m: m.group(0).replace(m.group(1), "[REDACTED]") if not _is_placeholder(m.group(1)) else m.group(0), text)


def luhn_ok(digits: str) -> bool:
    total, flip = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if flip:
            d = d * 2 - 9 if d * 2 > 9 else d * 2
        total += d
        flip = not flip
    return total % 10 == 0


PII_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
PII_CARD = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")
PII_PHONE = re.compile(r"(?<![\w.])(?:\+\d{1,3}[ .-]?|0)\d{2,3}[ .-]?\d{3}[ .-]?\d{3,4}(?![\w])")


def mask_pii(text: str) -> tuple[str, dict]:
    counts = {"email": 0, "card": 0, "phone": 0}

    def card(m):
        digits = re.sub(r"\D", "", m.group(0))
        if 13 <= len(digits) <= 19 and luhn_ok(digits):
            counts["card"] += 1
            return "[CARD]"
        return m.group(0)

    def sub(rx, label, key, s):
        def inner(m):
            counts[key] += 1
            return label
        return rx.sub(inner, s)

    text = sub(PII_EMAIL, "[EMAIL]", "email", text)
    text = PII_CARD.sub(card, text)
    text = sub(PII_PHONE, "[PHONE]", "phone", text)
    return text, counts


# --------------------------------------------------------------------------- phân tích lệnh Bash

SEP_RE = re.compile(r"&&|\|\||;|\||\n|(?<![&>])&(?![&>])")
TOKEN_SPLIT = re.compile(r"[\s<>()|;&`\"'=,${}]+")
SHELLS = ("sh", "bash", "zsh", "dash", "ksh")
WRAPPERS = ("sudo", "command", "time", "nohup", "exec", "builtin", "nice", "stdbuf", "timeout", "xargs", "doas")
MUTATING_WORDS = {"rm", "mv", "cp", "ln", "chmod", "chown", "chattr", "truncate", "tee", "dd", "install",
                  "rsync", "touch", "mkdir", "unlink", "shred", "ed"}
GIT_MUTATING = {"checkout", "restore", "rm", "mv", "apply", "stash", "clean", "reset", "update-index", "config"}
INLINE_WRITE_RE = re.compile(r"\b(write|unlink|remove|rmtree|rename|truncate|chmod|os\.system|subprocess|"
                             r"writeFile|appendFile|rmSync|unlinkSync|rename|copyfile|shutil)\b|open\s*\([^)]*['\"][wa+]")
REMOTE_EXEC_RES = [
    re.compile(r"\b(curl|wget|fetch)\b[^|;&\n]*\|\s*(sudo\s+)?(ba|z|da|k)?sh\b"),
    re.compile(r"\b(curl|wget|fetch)\b[^|;&\n]*\|\s*(sudo\s+)?(python[0-9.]*|node|perl|ruby|php)\b"),
    re.compile(r"\b(ba|z|da|k)?sh\s+<\(\s*(curl|wget)"),
    re.compile(r"\bsource\s+<\(\s*(curl|wget)"),
    re.compile(r"\b(eval|(ba|z)?sh\s+-c)\s+[\"']?\$\(\s*(curl|wget)"),
]
ENV_OBJECT_RE = re.compile(r"\b(os\.environ|process\.env|ENV)\b(?!\s*(\[|\.get\b|\.fetch\b|\.key\?|\.dig\b))")
ENV_ITER_RE = re.compile(r"(os\.environ|process\.env)\s*\.\s*(items|keys|values|copy)\s*\(|Object\.(entries|keys|values)\s*\(\s*process\.env")
TAMPER_ENV_RE = re.compile(r"\b(GUARDRAILS_[A-Z_]+|CLAUDE_PROJECT_DIR|CLAUDE_PLUGIN_ROOT)\s*=|\bunset\s+(GUARDRAILS_|CLAUDE_)|\benv\s+(-u|--unset)\s+(GUARDRAILS_|CLAUDE_)")
PROTECTED_MENTION_RE = re.compile(
    r"(^|[/\s'\"=])\.claude(/|$|\s|['\"])|\.mcp\.json|(^|[/\s'\"=])\.git/(hooks|config)|\.githooks|managed-settings|"
    r"Application Support/ClaudeCode|/etc/claude-code|\.pre-commit-config\.yaml|(^|[/\s])CODEOWNERS\b|guardrails-crew|crew-state")
READONLY_HEADS = {"cat", "grep", "rg", "ls", "head", "tail", "less", "more", "git", "find", "wc", "diff", "echo", "printf", "stat", "file"}
SYSTEM_PREFIXES = ("/etc", "/root", "/home", "/Users", "/var/log", "/private/etc", "/proc", "/sys", "/mnt", "/Volumes", "/boot")


TEMP_TEST_RE = re.compile(
    r"(^|/)(tmp|temp|\.tmp|scratch|__pycache__|\.pytest_cache|\.ruff_cache|\.mypy_cache|htmlcov|test-results|playwright-report|\.coverage)(/|$)"
    r"|(^|/)(tmp|temp|scratch)[-_.][^/]*$|\.(tmp|temp)$", re.I)


def is_temp_test_file(path: str) -> bool:
    """File/thư mục test hoặc đầu ra tạm thời: được xoá không cần duyệt."""
    return bool(TEMP_TEST_RE.search(norm(path)))


def split_segments(cmd: str) -> list[str]:
    segs: list[str] = []
    for m in re.finditer(r"\$\(([^()]*)\)|`([^`]*)`|[<>]\(([^()]*)\)", cmd):
        inner = m.group(1) or m.group(2) or m.group(3) or ""
        if inner.strip():
            segs.extend(s.strip() for s in SEP_RE.split(inner) if s.strip())
    segs.extend(s.strip() for s in SEP_RE.split(cmd) if s.strip())
    return segs


def words_of(seg: str) -> list[str]:
    try:
        return shlex.split(seg, posix=True)
    except ValueError:
        return seg.split()


def strip_wrappers(words: list[str]) -> tuple[list[str], list[str]]:
    """Bỏ các phép gán biến đầu dòng và lệnh bọc (sudo, env, timeout...). Trả về (lệnh, phép gán)."""
    i, assigns = 0, []
    while i < len(words):
        t = words[i]
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t):
            assigns.append(t)
            i += 1
        elif t == "env":
            i += 1
            while i < len(words) and (words[i].startswith("-") or "=" in words[i]):
                if "=" in words[i] and not words[i].startswith("-"):
                    assigns.append(words[i])
                i += 1
        elif t in WRAPPERS:
            i += 1
            while i < len(words) and words[i].startswith("-"):
                i += 1
            if t == "timeout" and i < len(words) and re.match(r"^\d", words[i]):
                i += 1
        else:
            break
    return words[i:], assigns


def git_parts(words: list[str]):
    """Nếu words là lệnh git: trả về (tùy chọn toàn cục, lệnh con, đối số) ngược lại None."""
    if not words or os.path.basename(words[0]) != "git":
        return None
    i, gopts = 1, []
    while i < len(words):
        w = words[i]
        if w in ("-c", "-C", "--git-dir", "--work-tree", "--namespace", "--exec-path"):
            gopts.append(w + "=" + (words[i + 1] if i + 1 < len(words) else ""))
            i += 2
        elif w.startswith("-"):
            gopts.append(w)
            i += 1
        else:
            break
    if i >= len(words):
        return gopts, "", []
    return gopts, words[i], words[i + 1:]


def git(root: str, *args: str, timeout: int = 30) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, timeout=timeout)


def current_branch(root: str) -> str:
    try:
        out = git(root, "rev-parse", "--abbrev-ref", "HEAD")
        name = out.stdout.strip()
        if name == "HEAD" or out.returncode != 0:
            out = git(root, "symbolic-ref", "--short", "-q", "HEAD")
            name = out.stdout.strip()
        return name
    except (OSError, subprocess.SubprocessError):
        return ""


def protected_branches(root: str | None = None) -> tuple[str, ...]:
    cfg = load_config(root)
    return tuple(cfg.get("protected_branches") or DEFAULT_PROTECTED_BRANCHES)


def is_protected_branch(name: str, root: str | None = None) -> bool:
    name = re.sub(r"^refs/heads/", "", name.lstrip("+"))
    for p in protected_branches(root):
        if name == p or name.startswith(p + "/") or name.startswith(p + "-"):
            return True
    return False


def commit_no_verify(args: list[str]) -> bool:
    value_flags = set("mFCctu")
    for a in args:
        if a == "--no-verify":
            return True
        if a.startswith("-") and not a.startswith("--") and len(a) > 1:
            for ch in a[1:]:
                if ch == "n":
                    return True
                if ch in value_flags:
                    break
    return False


def commit_all_flag(args: list[str]) -> bool:
    value_flags = set("mFCctu")
    for a in args:
        if a in ("--all",):
            return True
        if a.startswith("-") and not a.startswith("--") and len(a) > 1:
            for ch in a[1:]:
                if ch == "a":
                    return True
                if ch in value_flags:
                    break
    return False


SECRET_CMD_RES = [(re.compile(p, re.IGNORECASE), why) for p, why in [
    (r"^security\s+(-\S+\s+)*(find-\w*-?password|dump-keychain|export|find-identity|list-keychains)\b", "Keychain macOS"),
    (r"^gh\s+(-\S+\s+)*auth\s+(token|status\b.*(-t|--show-token))", "token GitHub"),
    (r"^git\s+(-\S+\s+)*credential\s+(fill|approve|reject)\b", "git credential"),
    (r"^(pass|gopass)\s+(show|-c|otp)\b|^op\s+(read|item\s+get|inject|run)\b|^bw\s+(get|unlock|export)\b", "trình quản lý mật khẩu"),
    (r"^gcloud\s+.*auth\s+(print-access-token|print-identity-token|application-default\s+print)", "token Google Cloud"),
    (r"^aws\s+(configure\s+(get|export)|sts\s+get-(session|federation)-token|ssm\s+get-parameters?\b.*--with-decryption|secretsmanager\s+get-secret-value)", "khoá AWS"),
    (r"^kubectl\s+.*(config\s+view\s+.*--raw|get\s+secrets?\b.*-o)", "secret Kubernetes"),
    (r"^(vault\s+(kv\s+get|read|token)|az\s+account\s+get-access-token|doctl\s+auth\s+init)", "kho bí mật"),
]]


def review_path(root: str) -> str:
    clean = lambda v, d: re.sub(r"[^A-Za-z0-9_-]", "", os.environ.get(v, d)) or d
    return os.path.join(root, ".claude", "crew-state", f"review-{clean('CREW_RUN', 'manual')}-{clean('CREW_DEPT', 'none')}.json")


def record_pending_review(root: str, role: str, description: str) -> str:
    """Nhân viên vừa xong một việc: ghi 'chờ đánh giá' và trả về mã (vd backend-2) để leader dùng với crew-dispatch review."""
    path = review_path(root)
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        data = {}
    key = f"{role}-{sum(1 for v in data.values() if v.get('role') == role) + 1}"
    data[key] = {"role": role, "task": description[:200], "status": "pending", "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    return key


def pending_reviews(root: str) -> list[str]:
    """Việc của nhân viên đã xong nhưng leader chưa đánh giá (trạng thái do hook agent-gate và crew-dispatch ghi)."""
    path = review_path(root)
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return []
    return [b for b, v in data.items() if isinstance(v, dict) and v.get("status") == "pending"] if isinstance(data, dict) else []


def sensitive_tokens(seg: str, redirect_only: bool = False) -> list[str]:
    text = seg
    if redirect_only:
        text = " ".join(m.group(1) for m in re.finditer(r">>?\s*([^\s;&|]+)", seg))
    hits = []
    for tok in TOKEN_SPLIT.split(text):
        if not tok:
            continue
        if is_sensitive_path(tok):
            hits.append(tok)
        elif any(ch in tok for ch in "*?[") and re.search(r"[A-Za-z0-9_]", tok):
            base = tok.rsplit("/", 1)[-1]
            for cand in SENSITIVE_GLOB_CANDIDATES:
                if cand.startswith(".") and not base.startswith("."):
                    continue
                if fnmatch.fnmatchcase(cand, base) and is_sensitive_path(cand):
                    hits.append(tok)
                    break
    return hits


def outside_tokens(seg: str, root: str, cwd: str) -> list[str]:
    hits = []
    if full_access():
        return hits
    for tok in TOKEN_SPLIT.split(seg):
        if not tok or not (tok.startswith(("/", "~", "..")) or "/../" in tok):
            continue
        if tok.startswith("//") or tok in ("/", "/dev/null", "/dev/stdout", "/dev/stderr"):
            continue
        try:
            ab = resolve(tok, root, cwd)
        except (OSError, ValueError):
            continue
        if inside_project(ab, root):
            continue
        home = os.path.realpath(os.path.expanduser("~"))
        if tok.startswith("..") or "/../" in tok or within(ab, home) or ab.startswith(SYSTEM_PREFIXES):
            hits.append(tok)
    return hits


def command_problem(cmd: str, root: str, cwd: str | None = None, depth: int = 0):
    """Phân tích một lệnh Bash. Trả về (lý do, là_sự_cố) hoặc None nếu cho qua."""
    cwd = cwd or root
    if depth > 3:
        return None
    for rx in REMOTE_EXEC_RES:
        if rx.search(cmd):
            return ("cấm tải và chạy script từ internet (curl/wget ... | sh)", False)
    if TAMPER_ENV_RE.search(cmd):
        return ("cấm đặt hoặc bỏ biến môi trường điều khiển guardrails (GUARDRAILS_*, CLAUDE_*)", True)
    if ENV_ITER_RE.search(cmd) or (re.search(r"\b(python[0-9.]*|node|ruby|perl)\b", cmd) and ENV_OBJECT_RE.search(cmd)
                                   and re.search(r"\b(print|dumps|console\.log|puts|dict|list|json)\b", cmd)):
        return ("cấm in toàn bộ biến môi trường (có thể chứa secret)", False)
    for seg in split_segments(cmd):
        problem = _segment_problem(seg, root, cwd, depth)
        if problem:
            return problem
    return None


def _segment_problem(seg: str, root: str, cwd: str, depth: int):
    words = words_of(seg)
    if not words:
        return None
    raw_first = [w for w in words if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", w)]
    cmdw, assigns = strip_wrappers(words)
    head = os.path.basename(cmdw[0]) if cmdw else ""
    args = cmdw[1:]
    is_echo = head in ("echo", "printf")

    # --- biến môi trường
    if raw_first and os.path.basename(raw_first[0]) == "env" and not any(
            not w.startswith("-") and "=" not in w for w in raw_first[1:]):
        return ("cấm in toàn bộ biến môi trường (env)", False)
    if head == "printenv":
        if not args or any(re.search(r"(KEY|TOKEN|SECRET|PASS|CRED)", a, re.I) for a in args):
            return ("cấm in biến môi trường (printenv)", False)
    if head in ("export", "declare", "typeset") and (not args or any(a in ("-p", "-x", "-px", "-xp") for a in args)):
        return ("cấm in toàn bộ biến môi trường (export/declare -p)", False)
    if head == "set" and not args:
        return ("cấm in toàn bộ biến môi trường (set)", False)
    if head == "compgen" and "-e" in args:
        return ("cấm liệt kê biến môi trường", False)

    # --- lệnh lấy bí mật
    for rx, why in SECRET_CMD_RES:
        if rx.search(" ".join([head, *args])):
            return (f"cấm lấy token, mật khẩu hoặc khoá ({why})", False)

    # --- shell lồng nhau
    if head in SHELLS and "-c" in args:
        idx = args.index("-c")
        if idx + 1 < len(args):
            inner = command_problem(args[idx + 1], root, cwd, depth + 1)
            if inner:
                return inner
    if head == "eval" and args:
        inner = command_problem(" ".join(args), root, cwd, depth + 1)
        if inner:
            return inner

    # --- file nhạy cảm
    hits = sensitive_tokens(seg, redirect_only=is_echo and not re.search(r"\$\(|`|<\(", seg))
    if hits:
        return (f"cấm đọc/ghi file nhạy cảm ({hits[0]}). Ghi câu hỏi vào QUESTIONS.md "
                f"(cần thông tin gì, cho việc nào, vì sao) rồi chuyển sang việc khác", False)

    # --- ngoài project
    out = outside_tokens(seg, root, cwd)
    if out and head not in ("echo", "printf"):
        return (f"đường dẫn nằm ngoài project: {out[0]}", False)

    # --- phá huỷ
    if head == "rm":
        loose = [a for a in args if not a.startswith("-") and not is_temp_test_file(a)]
        if loose:
            return (f"chỉ được xoá file test tạm thời (tmp/, *.tmp, tmp_*, __pycache__, .pytest_cache...); '{loose[0]}' không phải. "
                    f"Muốn xoá file khác thì hỏi leader, leader hỏi người dùng", False)
        for a in args:
            if a == "--recursive" or (a.startswith("-") and not a.startswith("--") and re.search(r"[rR]", a)):
                return ("cấm xoá đệ quy (rm -r)", False)
    if head == "find" and ("-delete" in args or ("-exec" in args and any(a in ("rm", "shred") for a in args))):
        return ("cấm find -delete / find -exec rm", False)
    if head in ("shred", "mkfs") or head.startswith("mkfs."):
        return (f"cấm lệnh phá huỷ dữ liệu ({head})", False)
    if head == "dd" and any(a.startswith("of=/dev/") for a in args):
        return ("cấm ghi thẳng vào thiết bị (dd of=/dev/...)", False)

    gp = git_parts(cmdw)
    if gp:
        gopts, sub, gargs = gp
        for g in gopts:
            if "hookspath" in g.lower():
                return ("cấm đổi core.hooksPath (vô hiệu hoá git hook)", True)
        if sub == "push":
            problem = _push_problem(gargs, root)
            if problem:
                return (problem, False)
        elif sub == "reset" and "--hard" in gargs:
            return ("cấm git reset --hard", False)
        elif sub == "clean" and any(a.startswith("-") and "f" in a for a in gargs):
            return ("cấm git clean -f", False)
        elif sub == "commit":
            if commit_no_verify(gargs):
                return ("cấm commit bỏ qua kiểm tra (--no-verify / -n)", False)
            if any(re.match(r"^(SKIP|HUSKY|PRE_COMMIT_ALLOW_NO_CONFIG)=", a) for a in assigns):
                return ("cấm bỏ qua hook commit bằng biến môi trường (SKIP/HUSKY)", True)
        elif sub == "config" and any("hookspath" in a.lower() for a in gargs):
            return ("cấm đổi core.hooksPath (vô hiệu hoá git hook)", True)
    if head == "gh":
        ghpos, skip = [], False
        for a in args:  # bỏ cờ toàn cục đứng trước lệnh con: gh -R owner/repo pr merge
            if skip:
                skip = False
            elif a in ("-R", "--repo", "--hostname"):
                skip = True
            elif not a.startswith("-"):
                ghpos.append(a)
        if ghpos[:2] == ["pr", "merge"]:
            return ("cấm merge Pull Request (leader là người bấm merge)", False)
        if ghpos[:1] == ["api"] and any(re.search(r"/pulls/[^/\s]+/merge\b", a) for a in args):
            return ("cấm merge Pull Request qua gh api", False)
        if ghpos[:2] in (["repo", "delete"], ["repo", "archive"]):
            return ("cấm xoá hoặc lưu trữ repo", False)
    if head == "pre-commit" and args and args[0] in ("uninstall", "clean"):
        return ("cấm gỡ pre-commit", True)

    # --- chạm vào cấu hình agent / hook
    if PROTECTED_MENTION_RE.search(seg):
        mutating = (
            head in MUTATING_WORDS
            or (head in ("sed", "perl") and any(re.match(r"^-[A-Za-z]*i|^--in-place", a) for a in args))
            or bool(re.search(r"(?<![0-9&])>", seg.replace("2>&1", "")))
            or (head not in READONLY_HEADS and bool(INLINE_WRITE_RE.search(seg)))
            or (gp is not None and gp[1] in GIT_MUTATING)
            or head in ("awk", "gawk") and "-i" in args
        )
        if mutating:
            return ("cấm sửa/xoá/di chuyển cấu hình agent, hook, MCP, git hook (đây là sự cố)", True)
    return None


def _push_problem(gargs: list[str], root: str):
    flags = [a for a in gargs if a.startswith("-")]
    pos = [a for a in gargs if not a.startswith("-")]
    for f in flags:
        if f in ("--force", "-f", "--mirror", "--delete", "-d", "--all", "--no-verify") or f.startswith("--force-with-lease"):
            return f"cấm git push với {f}"
        if not f.startswith("--") and len(f) > 1 and "f" in f[1:] and not f.startswith("-o"):
            return f"cấm git push với {f}"
    refspecs = pos[1:] if len(pos) > 1 else []
    branch = current_branch(root)
    if not refspecs:
        targets = [branch] if branch else []
    else:
        targets = []
        for r in refspecs:
            if r.startswith("+"):
                return "cấm git push cưỡng ép (refspec bắt đầu bằng +)"
            dst = r.split(":", 1)[1] if ":" in r else r
            targets.append(branch if dst == "HEAD" else dst)
    for t in targets:
        if not t:
            continue
        if is_protected_branch(t, root):
            return f"cấm push lên nhánh chính/bảo vệ ({t}); chỉ push lên nhánh agent/*"
        if is_auto() and not re.sub(r"^refs/heads/", "", t).startswith("agent/"):
            return f"agent tự động chỉ được push lên nhánh agent/* (đang thử: {t})"
    return None


# --------------------------------------------------------------------------- công cụ file

def tool_paths(tool: str, ti: dict) -> list[str]:
    paths = []
    for key in ("file_path", "path", "notebook_path"):
        if isinstance(ti.get(key), str) and ti[key]:
            paths.append(ti[key])
    return paths


def glob_sensitive(pattern: str) -> bool:
    if not isinstance(pattern, str) or not pattern:
        return False
    return bool(sensitive_tokens(pattern))


def file_tool_problem(tool: str, ti: dict, root: str, cwd: str):
    """Kiểm tra lời gọi công cụ file. Trả về (lý do, là_sự_cố) hoặc None."""
    for raw in tool_paths(tool, ti):
        ab = resolve(raw, root, cwd)
        if not inside_project(ab, root):
            return (f"đường dẫn nằm ngoài project: {raw}", False)
        rel = rel_to_root(ab, root) or ab
        if tool in WRITE_TOOLS:
            if is_protected_path(rel) or is_protected_path(ab):
                return (f"cấm sửa cấu hình agent/hook/MCP/git hook: {raw} (đây là sự cố)", True)
            if is_env_file(rel) or is_sensitive_path(rel):
                return (f"cấm sửa hoặc tạo file môi trường/nhạy cảm: {raw}", False)
        else:
            if is_sensitive_path(rel) or is_sensitive_path(ab):
                return (f"cấm đọc file nhạy cảm: {raw}. Ghi câu hỏi vào QUESTIONS.md "
                        f"(cần thông tin gì, cho việc nào, vì sao) rồi chuyển sang việc khác", False)
    if tool in ("Glob", "Grep"):
        for key in ("pattern", "glob"):
            if tool == "Glob" and key == "pattern" and glob_sensitive(ti.get(key)):
                return (f"cấm tìm file nhạy cảm bằng Glob: {ti.get(key)}", False)
            if tool == "Grep" and key == "glob" and glob_sensitive(ti.get(key)):
                return (f"cấm tìm trong file nhạy cảm bằng Grep: {ti.get(key)}", False)
    return None


# --------------------------------------------------------------------------- backlog

def pending_work(root: str):
    """Việc còn lại khi agent định dừng: ('dirty'|'backlog', mô tả) hoặc None."""
    try:
        status = git(root, "status", "--porcelain").stdout.splitlines()
    except (OSError, subprocess.SubprocessError):
        status = []
    dirty = [ln for ln in status if ".claude/crew-state" not in ln and "STOP_AGENT" not in ln]
    if dirty and os.environ.get("CREW_HUB") != "1":  # trong Crew Hub, hub tự commit khi thành viên gọi report
        return ("dirty", f"còn {len(dirty)} thay đổi chưa commit: chạy /verify, sửa lỗi rồi commit trước khi dừng")
    tasks = Path(root) / "TASKS.md"
    if tasks.exists():
        for line in tasks.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"^\s*[-*]\s*\[ \]\s*(.+)$", line)
            if m:
                return ("backlog", f"còn việc chưa xong trong TASKS.md, làm tiếp: {m.group(1).strip()}")
    return None


def stop_requested(root: str) -> bool:
    return (Path(root) / "STOP_AGENT").exists() or is_halted()


# --------------------------------------------------------------------------- chạy công cụ ngoài

def tool_cmd(name: str, default: list[str]) -> list[str]:
    """Cho phép ghi đè bằng GUARDRAILS_CMD_<NAME> (dùng cho môi trường đặc biệt và kiểm thử)."""
    override = os.environ.get("GUARDRAILS_CMD_" + name.upper().replace("-", "_"))
    return shlex.split(override) if override else default


def run_tool(cmd: list[str], cwd: str, timeout: int = 600) -> tuple[int, str]:
    exe = cmd[0]
    if shutil.which(exe) is None and not os.path.isabs(exe):
        return 127, f"chưa cài công cụ bắt buộc: {exe}"
    try:
        res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return 124, f"{' '.join(cmd)}: quá thời gian {timeout}s"
    except OSError as exc:
        return 126, f"{' '.join(cmd)}: {exc}"
    out = (res.stdout + res.stderr).strip().splitlines()
    text = "\n".join(out[-40:])
    if res.returncode != 0 and re.search(r"npx canceled due to missing packages|could not determine executable to run|"
                                         r"No module named (pytest|ruff)|command not found", text):
        return 0, ""  # công cụ kiểm tra chưa được cài ở dự án này: bỏ qua, không phải lỗi của code vừa sửa
    return res.returncode, text


def edited_files(event: dict, root: str) -> list[str]:
    """Đường dẫn tương đối (so với root) của file vừa được sửa."""
    ti = event.get("tool_input") or {}
    cwd = event.get("cwd") or root
    out = []
    for raw in tool_paths(event.get("tool_name", ""), ti):
        rel = rel_to_root(resolve(raw, root, cwd), root)
        if rel:
            out.append(rel)
    return out


def changed_files(root: str) -> list[str]:
    files: set[str] = set()
    for args in (("diff", "--name-only", "-z"), ("diff", "--cached", "--name-only", "-z"),
                 ("ls-files", "-o", "--exclude-standard", "-z")):
        try:
            out = git(root, *args).stdout
        except (OSError, subprocess.SubprocessError):
            continue
        files.update(p for p in out.split("\0") if p)
    return sorted(files)


# --------------------------------------------------------------------------- scope theo role

def load_scope(path: str | Path) -> dict:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        deny(f"không đọc được scope.json ({exc}); chặn theo nguyên tắc lỗi thì chặn", count=False)
        return {}


def bash_write_targets(seg: str) -> list[str]:
    targets = [m.group(1) for m in re.finditer(r"(?<![0-9&])>>?\|?\s*([^\s;&|<>]+)", seg.replace("2>&1", ""))]
    words = words_of(seg)
    cmdw, _ = strip_wrappers(words)
    if not cmdw:
        return targets
    head, args = os.path.basename(cmdw[0]), cmdw[1:]
    plain = [a for a in args if not a.startswith("-")]
    if head in ("rm", "mv", "cp", "touch", "mkdir", "ln", "install", "rsync", "chmod", "chown", "truncate", "tee", "unlink", "shred"):
        targets += plain
    elif head in ("sed", "perl") and any(re.match(r"^-[A-Za-z]*i|^--in-place", a) for a in args):
        targets += plain[1:] if head == "sed" else plain
    elif head == "dd":
        targets += [a[3:] for a in args if a.startswith("of=")]
    return [t for t in targets if t not in ("/dev/null", "/dev/stdout", "/dev/stderr")]


def scope_check(scope: dict, event: dict, mode: str):
    """Trả về (lý do, là_sự_cố) hoặc None."""
    root = CTX["root"] or project_root(event)
    cwd = event.get("cwd") or root
    tool = event.get("tool_name", "")
    ti = event.get("tool_input") or {}
    write = scope.get("write", [])
    deny_write = scope.get("deny_write", [])
    deny_read = scope.get("deny_read", [])
    deny_ext = tuple(scope.get("deny_ext", [])) if mode == "docs-only" else ()
    role = scope.get("role", "?")

    def writable(rel: str) -> bool:
        if rel in ALWAYS_WRITABLE:
            return True
        if matches_any(rel, deny_write) or not matches_any(rel, write):
            return False
        return not (deny_ext and rel.lower().endswith(deny_ext))

    if tool in WRITE_TOOLS:
        for raw in tool_paths(tool, ti):
            rel = rel_to_root(resolve(raw, root, cwd), root)
            if rel is None or not writable(rel):
                allowed = ", ".join(write) or "không có"
                return (f"role {role}: ghi ngoài scope bị cấm: {raw} (được ghi: {allowed}). "
                        f"Cần sửa chỗ khác thì nhắn thành viên 'coordinator' (send_message) kèm đường dẫn cần ghi và lý do để được cấp thêm vùng ghi", False)
    elif tool in READ_TOOLS and deny_read:
        for raw in tool_paths(tool, ti):
            rel = rel_to_root(resolve(raw, root, cwd), root)
            if rel and matches_any(rel, deny_read):
                return (f"role {role}: cấm đọc {raw} (dữ liệu/khoá nằm ngoài quyền của role)", False)
    elif tool == "Bash":
        cmd = ti.get("command", "")
        segs = split_segments(cmd)
        allow_cmds = scope.get("allow_commands")
        for seg in segs:
            gp = git_parts(strip_wrappers(words_of(seg))[0])
            seg_norm = "git " + gp[1] + " " + " ".join(gp[2]) if gp else seg
            if scope.get("require_review") and any(re.search(p, x) for p in scope["require_review"] for x in (seg, seg_norm)):
                waiting = pending_reviews(root)
                if waiting:
                    return (f"role {role}: còn nhánh nhân viên chưa được đánh giá ({', '.join(waiting)}). Chạy "
                            f"`crew-dispatch review <nhánh> <dat|khong-dat> \"<lý do + đề xuất tối ưu>\"` cho từng nhánh rồi làm tiếp", False)
            if scope.get("deny_commands") and any(re.search(p, x) for p in scope["deny_commands"] for x in (seg, seg_norm)):
                return (f"role {role}: lệnh bị cấm cho role này: {seg[:80]}", False)
            if deny_read:
                for tok in TOKEN_SPLIT.split(seg):
                    if tok:
                        rel = rel_to_root(resolve(tok, root, cwd), root) if "/" in tok or "." in tok else None
                        if rel and matches_any(rel, deny_read):
                            return (f"role {role}: cấm đọc {tok}", False)
        if allow_cmds is not None:
            if re.search(r"\$\(|`|<\(|(?<![0-9&])>", cmd.replace("2>&1", "")):
                return (f"role {role}: không cho phép thay thế lệnh hay chuyển hướng ghi file", False)
            for seg in segs:
                if not any(re.match(p, seg) for p in allow_cmds):
                    return (f"role {role}: lệnh không nằm trong danh sách cho phép: {seg[:80]}. "
                            f"Nhắn thành viên 'coordinator' hoặc leader nếu thật sự cần lệnh này", False)
        for seg in segs:
            for target in bash_write_targets(seg):
                rel = rel_to_root(resolve(target, root, cwd), root)
                if rel is None or not writable(rel):
                    return (f"role {role}: ghi ngoài scope bị cấm qua Bash: {target}", False)
            sub = git_parts(strip_wrappers(words_of(seg))[0])
            if sub and sub[1] in ("checkout", "restore", "switch", "merge", "rebase", "cherry-pick", "am", "apply",
                                  "stash", "pull", "reset") and mode == "readonly":
                return (f"role {role}: role chỉ đọc nên cấm git {sub[1]}", False)
    return None


def apply_grants(scope: dict) -> dict:
    """Vùng ghi do thành viên 'coordinator' cấp thêm trong lúc chạy (file do hub ghi, nằm ngoài worktree)."""
    path = os.environ.get("CREW_GRANTS_FILE")
    if not path:
        return scope
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        extra = [g for g in (data.get(os.environ.get("CREW_ROLE") or scope.get("role")) or {}).get("write", []) if isinstance(g, str)]
    except (OSError, ValueError, AttributeError):
        return scope
    return {**scope, "write": [*scope.get("write", []), *extra]} if extra else scope


def load_agent_scope(role: str) -> dict:
    """Vùng ghi và lệnh cấm của vai trò: dòng `scope:` (JSON một dòng) trong .claude/agents/<vai>.md."""
    path = Path(__file__).resolve().parent.parent / "agents" / f"{role}.md"
    try:
        line = next(x for x in path.read_text(encoding="utf-8").splitlines() if x.startswith("scope: "))
        return json.loads(line[len("scope: "):])
    except (OSError, ValueError, StopIteration) as exc:
        deny(f"không đọc được scope của vai '{role}' ({exc}); lỗi thì chặn", count=False)
        return {}


def scope_guard_main(mode: str = "default") -> None:
    event = read_event()
    scope = apply_grants(load_agent_scope(os.environ.get("CREW_ROLE", "")))
    problem = scope_check(scope, event, mode)
    if problem:
        deny(problem[0], incident=problem[1])
    allow()


# --------------------------------------------------------------------------- tiện ích cho hook của role

def layout_dir(root: str, name: str) -> str:
    return ((load_config(root).get("layout") or {}).get(name)) or name


def under(rel: str, directory: str) -> bool:
    return rel.startswith(directory.rstrip("/") + "/")


TEST_FILE_PATTERNS = ["tests/**", "**/tests/**", "e2e/**", "**/*.test.*", "**/*.spec.*", "**/test_*.py",
                      "**/*_test.py", "**/__tests__/**", "**/conftest.py"]


def is_test_file(rel: str) -> bool:
    return matches_any(rel, TEST_FILE_PATTERNS)


def run_test_files(root: str, files: list[str]) -> list[str]:
    """Chạy đúng các file test đã đổi. Trả về danh sách lỗi."""
    failures = []
    py = [f for f in files if f.endswith(".py")]
    js = [f for f in files if f.endswith((".ts", ".tsx", ".js", ".jsx", ".mjs"))]
    if py:
        code, out = run_tool(tool_cmd("pytest", ["python3", "-m", "pytest", "-q"]) + py, root)
        if code != 0:
            failures.append(f"pytest không đạt:\n{out}")
    if js:
        fe = layout_dir(root, "frontend")
        cwd = os.path.join(root, fe) if os.path.isdir(os.path.join(root, fe)) else root
        rels = [os.path.relpath(os.path.join(root, f), cwd) for f in js]
        code, out = run_tool(tool_cmd("vitest", ["npx", "--no-install", "vitest", "run"]) + rels, cwd)
        if code != 0:
            failures.append(f"vitest không đạt:\n{out}")
    return failures
