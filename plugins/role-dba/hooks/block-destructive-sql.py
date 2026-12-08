"""block-destructive-sql: PreToolUse. Trước khi chạy truy vấn, chặn xoá bảng/dữ liệu, DELETE/UPDATE không WHERE, xoá cột."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402

CLIENTS = {"psql", "mysql", "mariadb", "sqlite3", "sqlcmd", "duckdb", "snowsql", "clickhouse-client", "bq", "pgcli", "usql"}
PROD_HINT = re.compile(r"(?<![A-Za-z0-9])(prod|prd|production)(?![A-Za-z0-9])", re.I)


def strip_sql(sql):
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    sql = re.sub(r"--[^\n]*", " ", sql)
    return re.sub(r"\x27(?:[^\x27]|\x27\x27)*\x27", "\x27\x27", sql)


def sql_problem(sql):
    for stmt in strip_sql(sql).split(";"):
        s = " ".join(stmt.split()).lower()
        if not s:
            continue
        if re.search(r"\bdrop\s+(table|database|schema)\b", s):
            return "DROP TABLE/DATABASE/SCHEMA"
        if re.search(r"\btruncate\b", s):
            return "TRUNCATE"
        if re.search(r"\bdelete\s+from\b", s) and not re.search(r"\bwhere\b", s):
            return "DELETE không có WHERE"
        if re.search(r"(?<!\bon )\bupdate\b[^;]*\bset\b", s) and not re.search(r"\bwhere\b", s):
            return "UPDATE không có WHERE"
        if re.search(r"\balter\s+table\b.*\bdrop\b", s):
            return "ALTER TABLE ... DROP (xoá cột)"
    return None


def sql_from_bash(cmd, root, cwd):
    chunks = [cmd]
    for tok in re.split(r"[\s<>|;&]+", cmd):
        for cand in (tok.split("=", 1)[-1],):
            path = Path(g.resolve(cand, root, cwd)) if cand and not cand.startswith("-") else None
            if path and path.is_file() and path.suffix.lower() in (".sql", ".txt", ".psql") and g.inside_project(str(path), root):
                chunks.append(path.read_text(errors="replace"))
    return "\n;\n".join(chunks)


def main():
    ev = g.read_event()
    root, cwd = g.CTX["root"], ev.get("cwd") or g.CTX["root"]
    tool, ti = ev.get("tool_name", ""), ev.get("tool_input") or {}
    sql = None
    if tool == "Bash":
        cmd = ti.get("command", "")
        heads = {Path(w[0]).name for w in (g.strip_wrappers(g.words_of(s))[0] for s in g.split_segments(cmd)) if w}
        if heads & CLIENTS:
            if PROD_HINT.search(cmd):
                g.deny("chỉ được kết nối DB dev bằng tài khoản chỉ đọc; cấm chạm môi trường prod")
            sql = sql_from_bash(cmd, root, cwd)
    elif tool.startswith("mcp__"):
        sql = "\n;\n".join(str(ti[k]) for k in ("query", "sql", "statement") if isinstance(ti.get(k), str)) or None
    if sql:
        why = sql_problem(sql)
        if why:
            g.deny(f"truy vấn bị chặn ({why}). Việc phá huỷ dữ liệu do leader quyết, ghi đề xuất vào QUESTIONS.md")
    g.allow()


main()
