"""sql-guard: PreToolUse. Mọi vai trò: chặn truy vấn phá huỷ dữ liệu hoặc đổi quyền trước khi chạy.

Xét lệnh Bash có client database (psql, mysql, sqlite3, mongosh, redis-cli...; kể cả khi bọc bằng docker/kubectl exec)
và công cụ MCP có trường query/sql/statement. Không xét SQL chạy qua ORM hay script: lớp đó do review và quyền DB phía server lo.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402

CLIENTS = {"psql", "mysql", "mariadb", "sqlite3", "sqlcmd", "duckdb", "snowsql", "clickhouse-client", "bq", "pgcli", "usql",
           "mongosh", "mongo", "redis-cli"}
# chỉ quét công cụ MCP của database; công cụ tìm kiếm/tài liệu có trường query không phải SQL
DB_TOOL_TOKENS = {"sql", "postgres", "postgresql", "pg", "mysql", "mariadb", "sqlite", "mongo", "mongodb", "redis", "database", "db",
                  "supabase", "neon", "bigquery", "snowflake", "clickhouse", "duckdb", "dynamodb", "cockroach", "planetscale", "turso"}
PROD_HINT = re.compile(r"(?<![A-Za-z0-9])(prod|prd|production)(?![A-Za-z0-9])", re.I)
# điều kiện WHERE luôn đúng nên vẫn xoá/sửa toàn bộ bảng
ALWAYS_TRUE = re.compile(r"^\(*\s*(1\s*=\s*1|true|1|''\s*=\s*''|not\s+false|\w+(\.\w+)?\s+is\s+not\s+null)\s*\)*$")
OR_TRUE = re.compile(r"\bor\s+\(*\s*(1\s*=\s*1|true|''\s*=\s*'')\s*\)*(\s|$)")


TOKEN = re.compile(r"/\*.*?\*/|--[^\n]*|\$([A-Za-z_]*)\$(.*?)\$\1\$|\x27(?:[^\x27]|\x27\x27)*\x27", re.S)


def strip_sql(sql):
    """Bỏ chú thích và nội dung chuỗi trong MỘT lượt (nên '--' trong chuỗi không nuốt phần sau).
    Thân khối $$...$$ và chuỗi ngay sau EXECUTE là mã chạy được, nên được giữ lại để quét."""
    def sub(m):
        t = m.group(0)
        if t.startswith(("/*", "--")):
            return " "
        if t.startswith("$"):
            return " ; " + strip_sql(m.group(2)) + " ; "
        if re.search(r"\bexecute\s*\(?\s*$", sql[:m.start()], re.I):
            return " ; " + strip_sql(t[1:-1].replace("\x27\x27", "\x27")) + " ; "
        return "\x27\x27"
    return TOKEN.sub(sub, sql)


def broad_where(s):
    """True nếu câu DELETE/UPDATE không có WHERE hoặc WHERE luôn đúng."""
    m = re.search(r"\bwhere\b(.*)$", s)
    if not m:
        return True
    cond = m.group(1).strip()
    return bool(ALWAYS_TRUE.match(cond) or OR_TRUE.search(cond + " "))


def sql_problem(sql):
    for stmt in strip_sql(sql).split(";"):
        s = " ".join(stmt.split()).lower()
        if not s:
            continue
        if re.search(r"\bdrop\s+\w+", s):
            return "DROP"
        if re.search(r"\btruncate\b", s):
            return "TRUNCATE"
        if re.search(r"\b(grant|revoke)\b", s) or re.search(r"\balter\s+(role|user|default\s+privileges)\b", s):
            return "đổi quyền (GRANT/REVOKE/ALTER ROLE)"
        if re.search(r"\bcopy\b.*\b(program)\b|\bpg_read_file\b|\bpg_read_binary_file\b|\blo_import\b|\blo_export\b|\bload_file\s*\(|\binto\s+(out|dump)file\b", s):
            return "đọc/ghi file hoặc chạy lệnh từ phía DB"
        if re.search(r"\bdelete\s+from\b", s) and broad_where(s):
            return "DELETE không có WHERE (hoặc WHERE luôn đúng)"
        if re.search(r"(?<!\bon )(?<!\bdo )\bupdate\b[^;]*\bset\b", s) and broad_where(s):
            return "UPDATE không có WHERE (hoặc WHERE luôn đúng)"
        if re.search(r"\balter\s+table\b.*\bdrop\b", s):
            return "ALTER TABLE ... DROP (xoá cột)"
        if re.search(r"\b(flushall|flushdb)\b", s):
            return "xoá toàn bộ Redis (FLUSHALL/FLUSHDB)"
        if re.search(r"\.(deletemany|remove)\s*\(\s*(\{\s*\})?\s*\)|\.drop\s*\(\s*\)|\bdropdatabase\s*\(", s):
            return "MongoDB xoá toàn bộ (deleteMany({}), drop(), dropDatabase())"
    return None


def sql_from_bash(cmd, root, cwd):
    # đối số đã bỏ nháy và bỏ các tuỳ chọn (-c, --), để `--` của shell không bị coi là chú thích SQL
    chunks = [" ".join(w for w in g.words_of(seg) if not w.startswith("-")) for seg in g.split_segments(cmd)]
    for tok in re.split(r"[\s<>|;&]+", cmd):
        cand = tok.split("=", 1)[-1]
        path = Path(g.resolve(cand, root, cwd)) if cand and not cand.startswith("-") else None
        if path and path.is_file() and path.suffix.lower() in (".sql", ".txt", ".psql", ".js") and g.inside_project(str(path), root):
            chunks.append(path.read_text(errors="replace"))
    return "\n;\n".join(chunks)


def uses_sql_client(cmd):
    for seg in g.split_segments(cmd):
        if any(Path(w).name in CLIENTS for w in g.words_of(seg)):
            return True
    return False


def main():
    ev = g.read_event()
    root, cwd = g.CTX["root"], ev.get("cwd") or g.CTX["root"]
    tool, ti = ev.get("tool_name", ""), ev.get("tool_input") or {}
    sql = None
    if tool == "Bash":
        cmd = ti.get("command", "")
        if uses_sql_client(cmd):
            if PROD_HINT.search(cmd):
                g.deny("chỉ được kết nối DB dev bằng tài khoản chỉ đọc; cấm chạm môi trường prod")
            sql = sql_from_bash(cmd, root, cwd)
    elif tool.startswith("mcp__") and DB_TOOL_TOKENS & set(re.split(r"[_\W]+", tool.lower())):
        sql = "\n;\n".join(str(ti[k]) for k in ("query", "sql", "statement", "command", "script") if isinstance(ti.get(k), str)) or None
    if sql:
        why = sql_problem(sql)
        if why:
            g.deny(f"truy vấn bị chặn ({why}). Việc phá huỷ dữ liệu hoặc đổi quyền do leader quyết: ghi đề xuất vào QUESTIONS.md")
    g.allow()


main()
