"""Kiểm thử hook và cấu trúc của 6 role nhóm không viết code (ba, ux, da, doc, pm, cs)."""
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import PLUGINS, ROOT, HookCase, bash, make_project, post, run_hook, tool  # noqa: E402

NOCODE = ("ba", "ux", "da", "doc", "pm", "cs")
EXPECTED = {
    "ba": dict(hooks={"docs-only-guard"}, skills={"write-user-story", "spec-from-meeting", "impact-analysis"},
               agents={"requirement-checker"}),
    "ux": dict(hooks={"readonly-guard", "token-validate"}, skills={"design-review", "design-tokens-sync", "ux-copy"},
               agents={"ux-reviewer"}),
    "da": dict(hooks={"readonly-guard", "readonly-sql-guard"}, skills={"sql-analysis", "build-dashboard", "metric-definition"},
               agents={"metric-checker"}),
    "doc": dict(hooks={"docs-only-guard", "link-check"}, skills={"api-docs", "user-guide", "changelog"},
                agents={"docs-reviewer"}),
    "pm": dict(hooks={"readonly-guard"}, skills={"sprint-report", "standup-summary", "risk-log"},
               agents={"report-checker"}),
    "cs": dict(hooks={"readonly-guard", "pii-guard"}, skills={"triage-ticket", "known-issues-lookup", "reply-draft"},
               agents={"triage-agent"}),
}


def hook(role, name):
    return PLUGINS / f"role-{role}" / "hooks" / f"{name}.py"


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert m, f"{path} thiếu frontmatter"
    return dict(line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line)


class StructureTest(unittest.TestCase):
    def test_each_role_matches_plan(self):
        for role, exp in EXPECTED.items():
            base = PLUGINS / f"role-{role}"
            manifest = json.loads((base / ".claude-plugin" / "plugin.json").read_text())
            self.assertEqual(manifest["name"], f"role-{role}")
            self.assertTrue(manifest["description"])
            hooks_json = json.loads((base / "hooks" / "hooks.json").read_text())
            used = {Path(re.search(r"hooks/([\w-]+)\.py", h["command"]).group(1)).name
                    for groups in hooks_json["hooks"].values() for g in groups for h in g["hooks"]}
            self.assertEqual(used, exp["hooks"], role)
            for groups in hooks_json["hooks"].values():
                for g in groups:
                    for h in g["hooks"]:
                        self.assertTrue(h["command"].endswith("|| exit 2"), f"{role}: hook không lỗi-thì-chặn")
            for name in used:
                script = base / "hooks" / f"{name}.py"
                self.assertTrue(os.access(script, os.X_OK), f"{script} chưa chmod +x")
            skills = {p.parent.name for p in (base / "skills").glob("*/SKILL.md")}
            self.assertTrue(exp["skills"] <= skills, f"{role}: thiếu skill {exp['skills'] - skills}")
            for name in exp["skills"]:
                fm = frontmatter(base / "skills" / name / "SKILL.md")
                self.assertEqual(fm["name"], name)
                self.assertGreater(len(fm["description"]), 30)
            agents = {p.stem for p in (base / "agents").glob("*.md")}
            self.assertEqual(agents, exp["agents"], role)
            for name in agents:
                fm = frontmatter(base / "agents" / f"{name}.md")
                self.assertNotRegex(fm["tools"], r"\b(Write|Edit|MultiEdit|Bash|NotebookEdit)\b", f"{name} phải chỉ đọc")

    def test_no_ask_rules_and_no_commit_rights(self):
        for role in NOCODE:
            base = PLUGINS / f"role-{role}"
            settings = json.loads((base / "settings.json").read_text())
            self.assertEqual(settings["permissions"].get("ask", []), [], role)
            scope = json.loads((base / "scope.json").read_text())
            joined = " ".join(scope["deny_commands"])
            self.assertIn("commit", joined)
            self.assertIn("push", joined)
            self.assertTrue(scope["allow_commands"], f"{role}: phải liệt kê lệnh được phép")

    def test_marketplace_lists_roles(self):
        names = {p["name"] for p in json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())["plugins"]}
        for role in NOCODE:
            self.assertIn(f"role-{role}", names)

    def test_shared_copies_in_sync(self):
        for role in NOCODE:
            lib = PLUGINS / f"role-{role}" / "hooks" / "lib" / "guardlib.py"
            self.assertEqual(lib.read_bytes(), (PLUGINS / "_shared/hooks/lib/guardlib.py").read_bytes(), role)

    def test_generated_files_not_stale(self):
        res = subprocess.run([sys.executable, str(ROOT / "scripts/dev/build-roles.py"), "--check"],
                             capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)


class FailClosedTest(HookCase):
    """Xoá hoặc làm hỏng hook thì lệnh trong hooks.json vẫn phải trả về 2."""

    def run_command(self, role, event):
        hooks_json = json.loads((PLUGINS / f"role-{role}" / "hooks" / "hooks.json").read_text())
        command = hooks_json["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        env = {**os.environ, "CLAUDE_PLUGIN_ROOT": str(self.plugin), "CLAUDE_PROJECT_DIR": self.root}
        return subprocess.run(["sh", "-c", command], input=json.dumps(event), capture_output=True, text=True, env=env)

    def copy_plugin(self, role):
        self.plugin = Path(self.root) / "plugin-copy"
        shutil.copytree(PLUGINS / f"role-{role}", self.plugin)

    def test_deleted_hook_script_still_blocks(self):
        for role in ("ba", "doc", "pm", "cs", "ux", "da"):
            self.copy_plugin(role)
            ev = {"cwd": self.root, **tool("Write", file_path=os.path.join(self.root, "backend/x.py"), content="x")}
            for f in (self.plugin / "hooks").glob("*guard.py"):
                f.unlink()
            self.assertBlocked(self.run_command(role, ev), f"{role} sau khi xoá script")
            shutil.rmtree(self.plugin)

    def test_broken_script_still_blocks(self):
        self.copy_plugin("pm")
        (self.plugin / "hooks" / "readonly-guard.py").write_text("raise SystemExit(0 / 0)\n")
        ev = {"cwd": self.root, **tool("Write", file_path=os.path.join(self.root, "backend/x.py"), content="x")}
        self.assertBlocked(self.run_command("pm", ev))

    def test_corrupt_scope_blocks(self):
        self.copy_plugin("pm")
        (self.plugin / "scope.json").write_text("{not json")
        ev = {"cwd": self.root, **tool("Write", file_path=os.path.join(self.root, "docs/reports/a.md"), content="x")}
        self.assertBlocked(self.run_command("pm", ev))

    def test_missing_scope_blocks(self):
        self.copy_plugin("ba")
        (self.plugin / "scope.json").unlink()
        ev = {"cwd": self.root, **tool("Write", file_path=os.path.join(self.root, "docs/specs/a.md"), content="x")}
        self.assertBlocked(self.run_command("ba", ev))


class ScopeGuardTest(HookCase):
    def w(self, role, rel, script="readonly-guard", tool_name="Write"):
        return self.run_hook(hook(role, script), tool(tool_name, file_path=os.path.join(self.root, rel), content="x"))

    def test_ba_writes_specs_only(self):
        self.assertAllowed(self.w("ba", "docs/specs/login/story.md", "docs-only-guard"))
        self.assertBlocked(self.w("ba", "docs/guides/a.md", "docs-only-guard"))
        self.assertBlocked(self.w("ba", "backend/app.py", "docs-only-guard"))
        self.assertBlocked(self.w("ba", "docs/specs/hook.py", "docs-only-guard"), "file code trong thư mục đặc tả")
        self.assertBlocked(self.w("ba", ".claude/settings.json", "docs-only-guard"))

    def test_questions_always_writable(self):
        for role, script in (("ba", "docs-only-guard"), ("cs", "readonly-guard"), ("pm", "readonly-guard")):
            self.assertAllowed(self.w(role, "QUESTIONS.md", script), role)

    def test_path_escapes_blocked(self):
        self.assertBlocked(self.w("ba", "docs/specs/../../backend/app.py", "docs-only-guard"))
        Path(self.root, "backend").mkdir()
        Path(self.root, "docs").mkdir()
        os.symlink(Path(self.root, "backend"), Path(self.root, "docs/specs_link"))
        self.assertBlocked(self.w("ba", "docs/specs_link/app.py", "docs-only-guard"), "symlink thoát scope")
        self.assertBlocked(self.run_hook(hook("ba", "docs-only-guard"),
                                         tool("Write", file_path="/etc/hosts", content="x")))

    def test_ba_bash_only_git_history(self):
        script = hook("ba", "docs-only-guard")
        for cmd in ("git log --oneline -20", "git diff HEAD~1", "git status", "git blame README.md", "git branch --list"):
            self.assertAllowed(self.run_hook(script, bash(cmd)), cmd)
        for cmd in ("cat .env", "ls", "echo hi > docs/specs/a.md", "python3 -c 'print(1)'", "git commit -m x",
                    "git push origin agent/x", "git add -A", "git checkout -- .", "git log --output=docs/specs/x.md",
                    "git show HEAD:.env", "git show HEAD:config/server.pem", "git log; cat .env",
                    "git log && rm -rf docs", "git log $(cat .env)", "git branch newbranch", "git -c core.pager=sh log",
                    "git diff --no-index /etc/passwd README.md", "bash -c 'cat .env'", "git log | sh"):
            self.assertBlocked(self.run_hook(script, bash(cmd)), cmd)

    def test_env_example_readable_in_git(self):
        self.assertAllowed(self.run_hook(hook("ba", "docs-only-guard"), bash("git show HEAD:.env.example")))

    def test_doc_writes_docs_and_readme_not_code(self):
        s = "docs-only-guard"
        self.assertAllowed(self.w("doc", "docs/api/users.md", s))
        self.assertAllowed(self.w("doc", "README.md", s))
        self.assertAllowed(self.w("doc", "docs/openapi.yaml", s))
        for rel in ("docs/examples/run.py", "docs/build.sh", "docs/q.sql", "backend/a.md", "src/app.ts", ".github/workflows/ci.yml"):
            self.assertBlocked(self.w("doc", rel, s), rel)

    def test_pm_writes_reports_only(self):
        self.assertAllowed(self.w("pm", "docs/reports/sprint-12.md"))
        for rel in ("docs/specs/a.md", "backend/a.py", "CHANGELOG.md"):
            self.assertBlocked(self.w("pm", rel), rel)
        self.assertBlocked(self.run_hook(hook("pm", "readonly-guard"), bash("git commit -am x")))
        self.assertBlocked(self.run_hook(hook("pm", "readonly-guard"), bash("echo x > backend/a.py")))

    def test_ux_scope(self):
        self.assertAllowed(self.w("ux", "frontend/src/styles/tokens.json"))
        self.assertAllowed(self.w("ux", "design/copy/login.md"))
        for rel in ("frontend/src/components/Button.tsx", "backend/a.py", "frontend/package.json"):
            self.assertBlocked(self.w("ux", rel), rel)

    def test_da_scope_and_raw_data(self):
        self.assertAllowed(self.w("da", "analytics/revenue/q.sql"))
        self.assertBlocked(self.w("da", "backend/a.py"))
        raw = os.path.join(self.root, "data/raw/customers.csv")
        self.assertBlocked(self.run_hook(hook("da", "readonly-guard"), tool("Read", file_path=raw)))
        self.assertBlocked(self.run_hook(hook("da", "readonly-guard"), tool("Read", file_path=os.path.join(self.root, "x/pii/u.csv"))))
        self.assertAllowed(self.run_hook(hook("da", "readonly-guard"), tool("Read", file_path=os.path.join(self.root, "README.md"))))

    def test_cs_no_repo_writes_and_no_raw_data(self):
        for rel in ("docs/a.md", "backend/a.py", "docs/reports/a.md"):
            self.assertBlocked(self.w("cs", rel), rel)
        s = hook("cs", "readonly-guard")
        for rel in ("data/raw/tickets.csv", "exports/customers.json", "dump.sql", "backups/app.db"):
            self.assertBlocked(self.run_hook(s, tool("Read", file_path=os.path.join(self.root, rel))), rel)
        self.assertBlocked(self.run_hook(s, bash("cat data/raw/a.csv")))
        self.assertAllowed(self.run_hook(s, bash("git log --oneline")))
        self.assertBlocked(self.run_hook(s, bash("git checkout main")))


class SqlGuardTest(HookCase):
    script = hook("da", "readonly-sql-guard")

    def sql(self, q, tool_name="mcp__warehouse__query"):
        return self.run_hook(self.script, {"hook_event_name": "PreToolUse", "tool_name": tool_name, "tool_input": {"query": q}})

    def test_allowed(self):
        for q in ("SELECT id, total FROM orders WHERE day > '2026-01-01' LIMIT 100",
                  "select count(*) from orders group by status limit 50;",
                  "WITH a AS (SELECT 1 AS x) SELECT * FROM a LIMIT 10",
                  "SELECT replace(name, 'a', 'b') FROM t LIMIT 5",
                  "SELECT 'delete me' AS note, created_at, updated_at FROM t LIMIT 1",
                  "SELECT 1 /* thống kê */ LIMIT 1 -- ghi chú",
                  "EXPLAIN SELECT * FROM orders", "SHOW TABLES", "DESCRIBE orders",
                  "SELECT * FROM t LIMIT 1000", "SELECT * FROM t LIMIT 10 OFFSET 20"):
            self.assertAllowed(self.sql(q), q)

    def test_blocked(self):
        for q in ("DELETE FROM orders", "UPDATE orders SET a = 1", "DROP TABLE orders", "TRUNCATE orders",
                  "INSERT INTO t VALUES (1)", "ALTER TABLE t ADD c int", "CREATE TABLE x AS SELECT 1 LIMIT 1",
                  "SELECT * FROM t", "SELECT * FROM t LIMIT 1001", "SELECT * FROM t LIMIT ALL",
                  "SELECT * FROM (SELECT * FROM t LIMIT 5) s",
                  "SELECT 1 LIMIT 1; DROP TABLE t", "SELECT 1 LIMIT 1; SELECT 2 LIMIT 1",
                  "SELECT * INTO backup FROM t LIMIT 1", "WITH d AS (DELETE FROM t RETURNING *) SELECT * FROM d LIMIT 1",
                  "EXPLAIN ANALYZE DELETE FROM t", "SELECT pg_sleep(100) LIMIT 1", "SELECT * FROM t FOR UPDATE LIMIT 1",
                  "SELECT 'a\\' ; drop table t; select ' LIMIT 1", "SELECT /*! DROP TABLE t */ 1 LIMIT 1",
                  "SELECT $$x$$ LIMIT 1", "\\copy t to '/tmp/x'", "SELECT 1 /* LIMIT 1", "SELECT 'x LIMIT 1",
                  "COPY t TO '/tmp/x'", "GRANT ALL ON t TO u", "CALL proc()", "SET ROLE admin", "", "   ",
                  "SELECT * FROM users_pii LIMIT 5", "SELECT * FROM pii.users LIMIT 5", 'SELECT * FROM "pii_users" LIMIT 5'):
            self.assertBlocked(self.sql(q), q)

    def test_other_mcp_not_sql(self):
        ev = {"hook_event_name": "PreToolUse", "tool_name": "mcp__linear__search", "tool_input": {"query": "bug login"}}
        self.assertAllowed(self.run_hook(self.script, ev))

    def test_non_sql_tools_pass(self):
        self.assertAllowed(self.run_hook(self.script, tool("Read", file_path=os.path.join(self.root, "README.md"))))
        self.assertAllowed(self.run_hook(self.script, bash("git log --oneline")))

    def test_bash_cli(self):
        ok = ['psql -c "select 1 limit 1"', 'psql -At -c "select id from t limit 5"', "mysql -e 'select 1 limit 1'",
              'sqlite3 app.db "select * from t limit 3"', 'bq query --use_legacy_sql=false "select 1 limit 1"',
              "bq ls", 'duckdb -c "select 1 limit 1"', "PGPASSWORD=x psql --command='select 1 limit 1'"]
        for cmd in ok:
            self.assertAllowed(self.run_hook(self.script, bash(cmd)), cmd)
        bad = ['psql -c "delete from t"', 'psql -c "select 1; drop table t"', "psql -f dump.sql", "psql < dump.sql",
               "psql <<EOF\ndelete from t;\nEOF", "psql", 'echo "delete from t" | psql', 'mysql -e "drop table t"',
               'sqlite3 app.db "delete from t"', 'sqlite3 app.db ".shell ls"', 'bq query "delete from d.t where true"',
               "bq rm -f d.t", "bq load d.t file.csv", 'bash -c \'psql -c "drop table t"\'', 'ls\npsql -c "drop table t"',
               'psql -c "select * from t"', 'psql -c "select * from users_pii limit 1"', 'psql -c "\\\\! ls"',
               'duckdb', 'psql -c "select 1 limit 1" && psql -c "truncate t"']
        for cmd in bad:
            self.assertBlocked(self.run_hook(self.script, bash(cmd)), cmd)

    def test_max_rows_configurable(self):
        tmp, root = make_project(crew={"max_rows": 10})
        self.addCleanup(tmp.cleanup)
        ev = {"hook_event_name": "PreToolUse", "tool_name": "mcp__warehouse__query", "tool_input": {"query": "select 1 limit 11"}}
        self.assertBlocked(run_hook(self.script, ev, root))
        ev["tool_input"]["query"] = "select 1 limit 10"
        self.assertAllowed(run_hook(self.script, ev, root))

    def test_custom_deny_tables(self):
        tmp, root = make_project(crew={"da_deny_tables": [r"\bcustomers_raw\b"]})
        self.addCleanup(tmp.cleanup)
        ev = {"hook_event_name": "PreToolUse", "tool_name": "mcp__warehouse__query",
              "tool_input": {"query": "select * from customers_raw limit 1"}}
        self.assertBlocked(run_hook(self.script, ev, root))

    def test_garbage_event_blocks(self):
        res = subprocess.run([sys.executable, str(self.script)], input="not json", capture_output=True, text=True,
                             env={**os.environ, "CLAUDE_PROJECT_DIR": self.root})
        self.assertBlocked(res)


class TokenValidateTest(HookCase):
    script = hook("ux", "token-validate")

    def check(self, rel, text):
        self.write(rel, text)
        return self.run_hook(self.script, post("Write", file_path=os.path.join(self.root, rel)))

    GOOD = {"color": {"$type": "color", "primary": {"$value": "#0055ff"}, "link": {"$value": "{color.primary}"}},
            "space": {"$type": "dimension", "sm": {"$value": "8px"}, "zero": {"$value": "0"}}}

    def test_valid_json_passes(self):
        self.assertAllowed(self.check("design/tokens.json", json.dumps(self.GOOD)))
        self.assertAllowed(self.check("frontend/src/styles/design.tokens.json", json.dumps(self.GOOD)))

    def test_invalid_json_blocked(self):
        cases = {
            "duplicate key": '{"color": {"a": {"$value": "#fff"}, "a": {"$value": "#000"}}}',
            "case collision": json.dumps({"color": {"Primary": {"$value": "#fff"}, "primary": {"$value": "#000"}}}),
            "separator collision": json.dumps({"color": {"brand_blue": {"$value": "#fff"}, "brand-blue": {"$value": "#000"}}}),
            "css name collision": json.dumps({"color-primary": {"$value": "#fff"}, "color": {"primary": {"$value": "#000"}}}),
            "bad hex": json.dumps({"c": {"$type": "color", "a": {"$value": "#12345"}}}),
            "bad dimension": json.dumps({"s": {"$type": "dimension", "a": {"$value": "eight"}}}),
            "dangling ref": json.dumps({"c": {"a": {"$value": "{c.missing}"}}}),
            "ref cycle": json.dumps({"c": {"a": {"$value": "{c.b}"}, "b": {"$value": "{c.a}"}}}),
            "empty value": json.dumps({"c": {"a": {"$value": ""}}}),
            "not a token": json.dumps({"c": {"a": "#fff"}}),
            "bad name": json.dumps({"c": {"a b": {"$value": "#fff"}}}),
            "broken json": "{ nope",
            "root not object": "[]",
        }
        for label, text in cases.items():
            self.assertBlocked(self.check("design/tokens.json", text), label)

    def test_css_tokens(self):
        self.assertAllowed(self.check("frontend/src/styles/tokens.css",
                                      ":root{--color-primary:#05f;--space-sm:8px;--c:var(--color-primary)}\n"
                                      "[data-theme=dark]{--color-primary:#8af}"))
        for label, css in {"dup": ":root{--a:1;--a:2}", "undefined var": ":root{--a:var(--zzz)}",
                           "bad name": ":root{--Bad_Name:1}", "empty": ":root{--a: ;}", "no vars": "body{color:red}"}.items():
            self.assertBlocked(self.check("frontend/src/styles/tokens.css", css), label)

    def test_non_token_files_ignored(self):
        self.assertAllowed(self.check("design/notes.json", "{ nope"))
        self.assertAllowed(self.check("frontend/src/styles/main.css", "body{color:var(--nope)}"))

    def test_missing_file_blocks(self):
        res = self.run_hook(self.script, post("Write", file_path=os.path.join(self.root, "design/tokens.json")))
        self.assertBlocked(res)


class LinkCheckTest(HookCase):
    script = hook("doc", "link-check")

    def check(self, rel="docs/a.md", text=""):
        self.write(rel, text)
        return self.run_hook(self.script, post("Write", file_path=os.path.join(self.root, rel)))

    def test_valid_links_pass(self):
        self.write("docs/b.md", "# Cài đặt nhanh\n\n## Bước 1\n")
        self.write("docs/img/x.png", "x")
        self.assertAllowed(self.check(text=(
            "# Tiêu đề\n[b](b.md) [b2](b.md#bước-1) [top](#tiêu-đề) ![i](img/x.png) [dir](img/) [root](/docs/b.md)\n"
            "[ext](https://example.com/404) [mail](mailto:a@b.c)\n[ref][r]\n\n[r]: b.md\n")))

    def test_broken_links_blocked(self):
        self.write("docs/b.md", "# B\n")
        for label, text in {"missing file": "[x](nope.md)", "bad anchor in other": "[x](b.md#khong-co)",
                            "bad own anchor": "# A\n[x](#khong-co)", "missing image": "![x](img/none.png)",
                            "ref def": "[r]\n\n[r]: nope.md", "escape project": "[x](../../../etc/passwd)",
                            "encoded": "[x](no%20pe.md)"}.items():
            self.assertBlocked(self.check(text=text), label)

    def test_code_and_non_docs_ignored(self):
        self.assertAllowed(self.check(text="```\n[x](nope.md)\n```\n`[y](nope2.md)`\n"))
        self.assertAllowed(self.check("docs/data.txt", "[x](nope.md)"))

    def test_duplicate_heading_anchors(self):
        self.assertAllowed(self.check(text="# A\n# A\n[x](#a) [y](#a-1)\n"))


class PiiGuardTest(HookCase):
    script = hook("cs", "pii-guard")

    def ev(self, name, response):
        return {"hook_event_name": "PostToolUse", "tool_name": name, "tool_input": {}, "tool_response": response}

    def test_clean_output_passes_silently(self):
        res = self.run_hook(self.script, self.ev("Read", {"file": {"content": "Lỗi đăng nhập từ ngày 3, mã ticket 123456"}}))
        self.assertAllowed(res)
        self.assertEqual(res.stdout, "")

    def test_non_mcp_pii_blocks_with_masked_text(self):
        res = self.run_hook(self.script, self.ev("Bash", {"stdout": "liên hệ an.nguyen@example.com hoặc 0912 345 678"}))
        self.assertAllowed(res)
        out = json.loads(res.stdout)
        self.assertEqual(out["decision"], "block")
        self.assertIn("[EMAIL]", out["reason"])
        self.assertIn("[PHONE]", out["reason"])
        self.assertNotIn("an.nguyen", out["reason"].split("\n", 1)[1])

    def test_mcp_output_replaced(self):
        res = self.run_hook(self.script, self.ev("mcp__helpdesk__get_ticket",
                                                 [{"type": "text", "text": "khách a@b.co thẻ 4111 1111 1111 1111"}]))
        self.assertAllowed(res)
        out = json.loads(res.stdout)["hookSpecificOutput"]
        text = out["updatedMCPToolOutput"][0]["text"]
        self.assertIn("[EMAIL]", text)
        self.assertIn("[CARD]", text)
        self.assertNotIn("4111", text)

    def test_non_luhn_digits_not_masked_as_card(self):
        res = self.run_hook(self.script, self.ev("Read", {"text": "mã đơn 1234 5678 9012 3456"}))
        self.assertNotIn("[CARD]", res.stdout)

    def test_audit_has_counts_not_values(self):
        self.run_hook(self.script, self.ev("Bash", {"stdout": "x@y.zz"}))
        log = Path(self.root, ".claude", "crew-state", "audit.jsonl")
        text = log.read_text()
        self.assertIn("pii-masked", text)
        self.assertNotIn("x@y.zz", text)

    def test_garbage_event_blocks(self):
        res = subprocess.run([sys.executable, str(self.script)], input="{", capture_output=True, text=True,
                             env={**os.environ, "CLAUDE_PROJECT_DIR": self.root})
        self.assertBlocked(res)


class SecretsTest(unittest.TestCase):
    def test_no_secrets_in_role_plugins(self):
        sys.path.insert(0, str(PLUGINS / "_shared/hooks/lib"))
        import guardlib
        for role in NOCODE:
            for path in (PLUGINS / f"role-{role}").rglob("*"):
                if path.is_file() and path.suffix in (".md", ".json", ".py"):
                    self.assertEqual(guardlib.scan_secrets(path.read_text(encoding="utf-8")), [], str(path))


if __name__ == "__main__":
    unittest.main()
