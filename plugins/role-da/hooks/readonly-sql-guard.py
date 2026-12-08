#!/usr/bin/env python3
"""readonly-sql-guard (cc-da): trước khi truy vấn kho dữ liệu, chỉ cho lệnh đọc và giới hạn số dòng trả về.

Áp dụng cho: MCP kho dữ liệu (bigquery, postgres, snowflake...) và các CLI SQL trong Bash
(psql, mysql, sqlite3, duckdb, bq, snowsql...). Quy tắc, thiếu một là chặn:
- đúng một câu lệnh, bắt đầu bằng SELECT / WITH / EXPLAIN / SHOW / DESCRIBE / VALUES;
- không có từ khoá ghi/DDL, không SELECT INTO, không hàm có tác dụng phụ;
- không ký tự backslash (meta-command psql, escape chuỗi mơ hồ giữa các DB), không dollar-quote;
- câu SELECT phải kết thúc bằng LIMIT n với n <= max_rows (mặc định 1000);
- không đụng bảng dữ liệu cá nhân chưa ẩn danh (da_deny_tables trong .claude/crew.json).
Không đọc được SQL (file, stdin, heredoc) thì chặn. Lớp bảo vệ thật vẫn là tài khoản chỉ đọc của kho.
"""
import os
import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402

DEFAULT_MAX_ROWS = 1000
DEFAULT_DENY_TABLES = [r"(?<![a-z0-9])pii(?![a-z0-9])", r"[a-z0-9]_pii\b", r"\bpii_"]
WAREHOUSE_MCP = re.compile(r"(?i)^mcp__.*(warehouse|bigquery|postgres|snowflake|redshift|databricks|clickhouse"
                           r"|duckdb|athena|mysql|sqlite)")
SQL_KEYS = ("query", "sql", "statement", "command", "q")
READ_START = re.compile(r"^(select|with|explain|show|describe|desc|values)\b", re.I)
NO_LIMIT_START = re.compile(r"^(explain|show|describe|desc)\b", re.I)
FORBIDDEN_WORDS = re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|grant|revoke|merge|copy|call|exec|execute|vacuum|"
    r"attach|detach|install|load|unload|rename|upsert|refresh|reindex|cluster|lock|into|set|reset|prepare|"
    r"deallocate|begin|commit|rollback|pragma)\b|\breplace\b(?!\s*\()", re.I)
FORBIDDEN_FUNCS = re.compile(
    r"\b(pg_sleep|pg_read_file|pg_read_binary_file|pg_ls_dir|lo_import|lo_export|dblink\w*|nextval|setval|"
    r"load_file|pg_terminate_backend|pg_cancel_backend|set_config|sleep|benchmark|xp_cmdshell|system)\s*\(", re.I)
FINAL_LIMIT = re.compile(r"\blimit\s+(\d+)(\s+offset\s+\d+)?\s*$", re.I)
FETCH_FIRST = re.compile(r"\bfetch\s+(?:first|next)\s+(\d+)\s+rows?\s+only\s*$", re.I)

# CLI SQL: (cờ ngắn, cờ dài) mang SQL
CLI_SQL_FLAGS = {
    "psql": ("c", "command"), "usql": ("c", "command"), "mysql": ("e", "execute"), "mariadb": ("e", "execute"),
    "snowsql": ("q", "query"), "clickhouse-client": ("q", "query"), "clickhouse": ("q", "query"),
    "sqlcmd": ("Q", "query"), "trino": (None, "execute"), "duckdb": ("c", "command"),
}
CLI_FILE_FLAGS = {"file", "input-file", "init", "script"}
POSITIONAL_SQL_CLIS = ("sqlite3", "duckdb")
BQ_READ_SUBCOMMANDS = {"ls", "show", "head", "version", "help", "info"}
OPERATOR_TOKENS = {";", "&&", "||", "|", "&", "|&", "(", ")"}
REDIRECT_IN = {"<", "<<", "<<<", "<&"}


def max_rows(root: str) -> int:
    try:
        return int(os.environ.get("GUARDRAILS_MAX_ROWS") or g.load_config(root).get("max_rows", DEFAULT_MAX_ROWS))
    except (TypeError, ValueError):
        return DEFAULT_MAX_ROWS


def sanitize(sql: str) -> str:
    """Bỏ comment, rỗng hoá chuỗi '...'; giữ nội dung identifier "..." và `...`. Lỗi nếu không đóng."""
    out, i, n = [], 0, len(sql)
    while i < n:
        c = sql[i]
        if sql.startswith("--", i):
            j = sql.find("\n", i)
            i = n if j < 0 else j
            out.append(" ")
        elif sql.startswith("/*", i):
            j = sql.find("*/", i + 2)
            if j < 0:
                raise ValueError("comment không đóng")
            i = j + 2
            out.append(" ")
        elif c == "'":
            j = i + 1
            while True:
                j = sql.find("'", j)
                if j < 0:
                    raise ValueError("chuỗi không đóng")
                if sql.startswith("''", j):
                    j += 2
                    continue
                break
            out.append("''")
            i = j + 1
        elif c in ('"', "`"):
            j = sql.find(c, i + 1)
            if j < 0:
                raise ValueError("identifier không đóng")
            out.append(" " + sql[i + 1:j] + " ")
            i = j + 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


def sql_problem(sql: str, root: str) -> str | None:
    if "\\" in sql:
        return "SQL chứa ký tự backslash (meta-command psql hoặc escape chuỗi): không cho phép"
    if "/*!" in sql or "/*+" in sql:
        return "SQL chứa comment thực thi được (/*! ... */): không cho phép"
    try:
        text = sanitize(sql)
    except ValueError as exc:
        return f"SQL không phân tích được ({exc}): chặn"
    if re.search(r"\$[A-Za-z_]*\$", text):
        return "SQL dùng dollar-quote ($$...$$): không cho phép"
    stmt = text.strip()
    stmt = stmt[:-1].strip() if stmt.endswith(";") else stmt
    if not stmt:
        return "SQL rỗng"
    if ";" in stmt:
        return "chỉ cho phép đúng một câu lệnh mỗi lần truy vấn"
    if not READ_START.match(stmt):
        return "chỉ cho phép truy vấn đọc (SELECT/WITH/EXPLAIN/SHOW/DESCRIBE)"
    m = FORBIDDEN_WORDS.search(stmt) or FORBIDDEN_FUNCS.search(stmt)
    if m:
        return f"truy vấn chứa phần không phải đọc thuần: {m.group(0).strip()}"
    patterns = g.load_config(root).get("da_deny_tables") or DEFAULT_DENY_TABLES
    for pattern in patterns:
        if re.search(pattern, stmt, re.I):
            return ("không được đọc bảng có dữ liệu cá nhân chưa ẩn danh; dùng bảng đã ẩn danh hoặc ghi câu hỏi "
                    "vào QUESTIONS.md cho leader")
    if NO_LIMIT_START.match(stmt):
        return None
    limit = max_rows(root)
    m = FINAL_LIMIT.search(stmt) or FETCH_FIRST.search(stmt)
    if not m:
        return f"truy vấn phải kết thúc bằng LIMIT n (n <= {limit})"
    if int(m.group(1)) > limit:
        return f"LIMIT {m.group(1)} vượt trần {limit} dòng"
    return None


# --------------------------------------------------------------------------- Bash

def normalize_newlines(cmd: str) -> str:
    """Xuống dòng ngoài dấu nháy là dấu phân cách lệnh; trong dấu nháy giữ nguyên."""
    out, quote, esc = [], "", False
    for ch in cmd:
        if esc:
            esc = False
        elif ch == "\\" and quote != "'":
            esc = True
        elif quote:
            quote = "" if ch == quote else quote
        elif ch in ("'", '"'):
            quote = ch
        elif ch == "\n":
            out.append(" ; ")
            continue
        out.append(ch)
    return "".join(out)


def tokenize(cmd: str) -> list[str]:
    lex = shlex.shlex(normalize_newlines(cmd), posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    lex.commenters = ""
    return list(lex)


def flag_value(args: list[str], short: str | None, long: str | None):
    """Giá trị của cờ mang SQL. Trả về (đã_thấy, giá_trị|None)."""
    for i, a in enumerate(args):
        nxt = args[i + 1] if i + 1 < len(args) else None
        if long and a == f"--{long}":
            return True, nxt
        if long and a.startswith(f"--{long}="):
            return True, a.split("=", 1)[1]
        if short and re.fullmatch(rf"-[A-Za-z]*{re.escape(short)}", a):
            return True, nxt
        if short and a.startswith(f"-{short}") and len(a) > 2:
            return True, a[2:]
    return False, None


def uses_file_flag(args: list[str]) -> bool:
    for a in args:
        if a.startswith("--"):
            if a[2:].split("=", 1)[0] in CLI_FILE_FLAGS:
                return True
        elif re.fullmatch(r"-[A-Za-z]+", a) and re.search(r"[fi]", a[1:]) and a[1:] not in ("A", "t", "At", "tA"):
            return True
    return False


def bash_problem(cmd: str, root: str, depth: int = 0) -> str | None:
    if depth > 3:
        return None
    try:
        tokens = tokenize(cmd)
    except ValueError:
        return "không phân tích được lệnh Bash chứa SQL: chặn"
    for i, tok in enumerate(tokens):
        head = os.path.basename(tok)
        args = []
        for t in tokens[i + 1:]:
            if t in OPERATOR_TOKENS:
                break
            args.append(t)
        if head in g.SHELLS and "-c" in args and args.index("-c") + 1 < len(args):
            inner = bash_problem(args[args.index("-c") + 1], root, depth + 1)
            if inner:
                return inner
        if head not in CLI_SQL_FLAGS and head not in POSITIONAL_SQL_CLIS and head != "bq":
            continue
        problem = cli_problem(head, args, root)
        if problem:
            return problem
    return None


def cli_problem(head: str, args: list[str], root: str) -> str | None:
    if any(a in REDIRECT_IN for a in args):
        return f"{head}: không cho đọc SQL từ stdin/heredoc/file; truyền SQL bằng tham số để guard kiểm được"
    if head == "bq":
        positional = [a for a in args if not a.startswith("-")]
        if not positional or positional[0] not in ({"query"} | BQ_READ_SUBCOMMANDS):
            return "bq: chỉ cho phép bq query và các lệnh xem (ls, show, head)"
        if positional[0] != "query":
            return None
        sqls = positional[1:]
        return sql_problem(sqls[-1], root) if sqls else "bq query: không thấy câu SQL"
    if uses_file_flag(args):
        return f"{head}: không cho đọc SQL từ file; truyền SQL bằng tham số để guard kiểm được"
    short, long = CLI_SQL_FLAGS.get(head, (None, None))
    seen, value = flag_value(args, short, long) if (short or long) else (False, None)
    if seen:
        return sql_problem(value, root) if value else f"{head}: cờ SQL thiếu giá trị"
    if head in POSITIONAL_SQL_CLIS:
        positional = [a for a in args if not a.startswith("-")]
        if len(positional) >= 2:
            return sql_problem(positional[-1], root)
    return f"{head}: không thấy câu SQL trong tham số (chế độ tương tác hoặc stdin không được kiểm)"


# --------------------------------------------------------------------------- main

def main() -> None:
    event = g.read_event()
    root = g.CTX["root"]
    tool = event.get("tool_name", "")
    ti = event.get("tool_input") or {}
    problem = None
    if tool == "Bash":
        problem = bash_problem(ti.get("command", ""), root)
    elif WAREHOUSE_MCP.match(tool):
        for key in SQL_KEYS:
            if isinstance(ti.get(key), str):
                problem = sql_problem(ti[key], root)
                break
    if problem:
        g.deny(f"readonly-sql-guard: {problem}")
    g.allow()


main()
