import json
import os
import subprocess
import unittest
from pathlib import Path

from harness import HookCase, PLUGINS, bash, post, sh, tool

H = PLUGINS / "common" / "hooks"
SECRET_SCAN, PROMPT = H / "secret-scan.py", H / "prompt-secret-check.py"
AUDIT, BACKLOG, NOTIFY = H / "audit-log.py", H / "continue-backlog.py", H / "notify-leader.py"
CONFIG, INTEGRITY, VBC = H / "config-watch.py", H / "integrity-check.py", H / "verify-before-commit.py"
SQL = H / "sql-guard.py"


def fake_aws():
    return "AK" + "IA" + "ABCDEFGHIJKLMNOP"  # ghép lúc chạy để Gitleaks không báo file test


def fake_assignment():
    name, value = "api_" + "key", "q8Zr" + "T2mK7vLx9Pw"
    return name + " = " + chr(34) + value + chr(34)


def fake_github():
    return "gh" + "p_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"


class SecretScanTests(HookCase):
    def test_flags_secret_in_edited_file(self):
        self.write("app.py", f'KEY = "{fake_aws()}"\n')
        res = self.run_hook(SECRET_SCAN, post("Write", file_path=os.path.join(self.root, "app.py")))
        self.assertBlocked(res)
        self.assertNotIn(fake_aws(), res.stderr, "không được in giá trị secret")

    def test_flags_private_key_and_generic(self):
        self.write("k.txt", "-----BEGIN " + "RSA PRIVATE KEY-----\nabc\n")
        self.assertBlocked(self.run_hook(SECRET_SCAN, post("Edit", file_path=os.path.join(self.root, "k.txt"))))
        self.write("c.py", 'pass' + 'word = "Sup3rS3cret' + 'Value99"\n')
        self.assertBlocked(self.run_hook(SECRET_SCAN, post("Edit", file_path=os.path.join(self.root, "c.py"))))

    def test_clean_and_placeholder_pass(self):
        self.write("ok.py", 'password = os.environ["PASSWORD"]\ntoken = "changeme-example-value"\nx = 1\n')
        self.assertAllowed(self.run_hook(SECRET_SCAN, post("Write", file_path=os.path.join(self.root, "ok.py"))))


class PromptSecretTests(HookCase):
    def test_blocks_pasted_secret(self):
        for text in [f"dùng key {fake_aws()} nhé", f"token {fake_github()}", "-----BEGIN " + "PRIVATE KEY-----", fake_assignment()]:
            res = self.run_hook(PROMPT, {"hook_event_name": "UserPromptSubmit", "prompt": text})
            self.assertBlocked(res, text[:20])
        self.assertNotIn(fake_aws(), res.stderr)

    def test_normal_prompt_passes(self):
        res = self.run_hook(PROMPT, {"hook_event_name": "UserPromptSubmit", "prompt": "Làm việc đầu tiên trong TASKS.md"})
        self.assertAllowed(res)


class AuditLogTests(HookCase):
    def test_logs_command_and_masks_secret(self):
        self.assertAllowed(self.run_hook(AUDIT, post("Bash", command=f"echo {fake_aws()}")))
        self.assertAllowed(self.run_hook(AUDIT, post("Edit", file_path="a.py")))
        text = Path(self.root, ".claude", "crew-state", "audit.jsonl").read_text()
        self.assertIn("echo", text)
        self.assertIn("a.py", text)
        self.assertNotIn(fake_aws(), text)

    def test_unwritable_state_blocks(self):
        res = self.run_hook(AUDIT, post("Bash", command="ls"), env={"GUARDRAILS_STATE_DIR": "/proc/nope/x"})
        self.assertBlocked(res)


class ContinueBacklogTests(HookCase):
    STOP = {"hook_event_name": "Stop"}

    def test_inactive_outside_auto(self):
        self.write("TASKS.md", "- [ ] việc A\n")
        self.assertAllowed(self.run_hook(BACKLOG, self.STOP))

    def test_blocks_stop_when_tasks_remain(self):
        self.write("TASKS.md", "- [x] xong\n- [ ] việc B\n")
        sh(self.root, "git", "add", "TASKS.md")
        sh(self.root, "git", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "t")
        res = self.run_hook(BACKLOG, self.STOP, auto=True)
        self.assertBlocked(res)
        self.assertIn("việc B", res.stderr)

    def test_blocks_stop_with_uncommitted_changes(self):
        self.write("a.py", "x=1\n")
        res = self.run_hook(BACKLOG, self.STOP, auto=True)
        self.assertBlocked(res)
        self.assertIn("verify", res.stderr)

    def test_allows_when_all_done_and_clean(self):
        self.write("TASKS.md", "- [x] xong\n")
        sh(self.root, "git", "add", "TASKS.md")
        sh(self.root, "git", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "t")
        self.assertAllowed(self.run_hook(BACKLOG, self.STOP, auto=True))

    def test_stop_signal_allows(self):
        self.write("TASKS.md", "- [ ] việc\n")
        self.write("STOP_AGENT", "")
        self.assertAllowed(self.run_hook(BACKLOG, self.STOP, auto=True))


class NotifyLeaderTests(HookCase):
    def test_new_question_is_notified(self):
        res = self.run_hook(NOTIFY, post("Write", file_path=os.path.join(self.root, "QUESTIONS.md")))
        self.assertAllowed(res)
        self.assertIn("new-question", Path(self.root, ".claude", "crew-state", "notifications.log").read_text())

    def test_stop_with_backlog_is_not_a_real_stop(self):
        self.write("TASKS.md", "- [ ] việc\n")
        sh(self.root, "git", "add", "TASKS.md")
        sh(self.root, "git", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "t")
        self.assertAllowed(self.run_hook(NOTIFY, {"hook_event_name": "Stop"}))
        self.assertFalse(Path(self.root, ".claude", "crew-state", "notifications.log").exists())

    def test_real_stop_is_notified(self):
        self.assertAllowed(self.run_hook(NOTIFY, {"hook_event_name": "Stop"}))
        self.assertIn("stopped", Path(self.root, ".claude", "crew-state", "notifications.log").read_text())


class ConfigWatchTests(HookCase):
    def test_blocks_changed_settings_in_auto(self):
        for src in ("project_settings", "user_settings", "local_settings"):
            ev = {"hook_event_name": "ConfigChange", "source": src, "file_path": "x"}
            self.assertBlocked(self.run_hook(CONFIG, ev, auto=True), src)

    def test_policy_changes_and_interactive_pass(self):
        ev = {"hook_event_name": "ConfigChange", "source": "policy_settings"}
        self.assertAllowed(self.run_hook(CONFIG, ev, auto=True))
        ev["source"] = "project_settings"
        self.assertAllowed(self.run_hook(CONFIG, ev))


class IntegrityTests(HookCase):
    def make_managed(self, tamper=False):
        import hashlib
        d = Path(self.root, "managed")
        (d / "hooks").mkdir(parents=True)
        (d / "hooks" / "guard.py").write_text("print(1)\n")
        manifest = f"{hashlib.sha256((d / 'hooks' / 'guard.py').read_bytes()).hexdigest()}  hooks/guard.py\n"
        (d / "MANIFEST.sha256").write_text(manifest)
        (d / "FINGERPRINT").write_text(hashlib.sha256(manifest.encode()).hexdigest())
        if tamper:
            (d / "hooks" / "guard.py").write_text("pass\n")
        return d

    def event(self):
        return {"hook_event_name": "SessionStart"}

    def test_matching_fingerprint_passes(self):
        d = self.make_managed()
        self.assertAllowed(self.run_hook(INTEGRITY, self.event(), env={"GUARDRAILS_MANAGED_DIR": str(d)}, auto=True))

    def test_tampered_hook_halts_agent(self):
        d = self.make_managed(tamper=True)
        res = self.run_hook(INTEGRITY, self.event(), env={"GUARDRAILS_MANAGED_DIR": str(d)}, auto=True)
        self.assertBlocked(res)
        self.assertTrue(Path(self.root, ".claude", "crew-state", "halt").exists())

    def test_deleted_hook_detected(self):
        d = self.make_managed()
        (d / "hooks" / "guard.py").unlink()
        self.assertBlocked(self.run_hook(INTEGRITY, self.event(), env={"GUARDRAILS_MANAGED_DIR": str(d)}, auto=True))

    def test_missing_managed_dir_blocks_only_auto(self):
        env = {"GUARDRAILS_MANAGED_DIR": os.path.join(self.root, "nope")}
        self.assertBlocked(self.run_hook(INTEGRITY, self.event(), env=env, auto=True))
        self.assertAllowed(self.run_hook(INTEGRITY, self.event(), env=env))


FAKE_OK = {"verify": {"backend_lint": [["true"]], "backend_test": [["true"]], "frontend_lint": [["true"]],
                      "frontend_test": [["true"]], "workflow_lint": [["true"]]}}
FAKE_RED = {"verify": {k: [["false"]] for k in FAKE_OK["verify"]}}


class SqlGuardTests(HookCase):
    BAD = ["DROP TABLE users", "drop database app", "DROP SCHEMA public CASCADE", "DROP USER bob", "DROP INDEX i", "drop if exists t",
           "TRUNCATE users", "truncate table a", "DELETE FROM users", "delete from users;", "UPDATE users SET a = 1",
           "DELETE FROM users WHERE 1=1", "delete from users where true", "DELETE FROM users WHERE 'a'='a'",
           "DELETE FROM users WHERE id > 0 OR 1=1", "DELETE FROM users WHERE id IS NOT NULL", "UPDATE u SET a=1 WHERE (1=1)",
           "ALTER TABLE users DROP COLUMN email", "GRANT ALL ON users TO bob", "REVOKE SELECT ON users FROM bob", "ALTER ROLE a SUPERUSER",
           "COPY t FROM PROGRAM 'id'", "select pg_read_file('/etc/passwd')", "select 1; delete from t", "/* where */ delete from t",
           "-- where\nDELETE FROM t", "SELECT '--'; DROP TABLE t", "DO $$ BEGIN DROP TABLE t; END $$",
           "DO $$ BEGIN EXECUTE 'DROP TABLE t'; END $$", "DELETE FROM t -- where x", "FLUSHALL", "db.users.deleteMany({})", "db.users.drop()", "db.dropDatabase()"]
    GOOD = ["SELECT * FROM users LIMIT 5", "DELETE FROM users WHERE id = 1", "UPDATE users SET a=1 WHERE id=2", "EXPLAIN SELECT 1",
            "ALTER TABLE users ADD COLUMN x int", "select 'drop table x'", "CREATE INDEX i ON t(a)", "SELECT 1 WHERE 1=1",
            "insert into t values (1) on conflict (id) do update set a=1", "db.users.deleteMany({status: 'x'})", "db.users.find({})"]

    def test_blocks_destructive_for_every_client_and_mcp(self):
        for sql in self.BAD:
            self.assertBlocked(self.run_hook(SQL, bash(f"psql -h localhost -c \"{sql}\"")), sql)
            self.assertBlocked(self.run_hook(SQL, tool("mcp__pg__query", query=sql)), "mcp " + sql)

    def test_scans_only_database_mcp_tools(self):
        self.assertBlocked(self.run_hook(SQL, tool("mcp__supabase__execute_sql", query="DROP TABLE t")))
        for name in ("mcp__claude_ai_Notion__search", "mcp__claude_ai_Claude_Docs__query", "mcp__jira__search_issues"):
            self.assertAllowed(self.run_hook(SQL, tool(name, query="how to drop table in postgres")), name)

    def test_blocks_wrapped_clients(self):
        for cmd in ['docker exec db psql -U app -c "DELETE FROM users"', 'kubectl exec pod -- psql -c "DROP TABLE t"',
                    'mysql -e "TRUNCATE users"', 'sqlite3 app.db "DELETE FROM users"', "mongosh --eval 'db.users.deleteMany({})'",
                    "redis-cli FLUSHALL", 'echo x | psql -c "UPDATE users SET a=1"']:
            self.assertBlocked(self.run_hook(SQL, bash(cmd)), cmd)

    def test_allows_safe_and_unrelated(self):
        for sql in self.GOOD:
            self.assertAllowed(self.run_hook(SQL, bash(f"psql -h localhost -c \"{sql}\"")), sql)
        for cmd in ["ls -la", 'git commit -m "delete from users"', "echo drop table x", "alembic upgrade head"]:
            self.assertAllowed(self.run_hook(SQL, bash(cmd)), cmd)
        self.assertAllowed(self.run_hook(SQL, tool("Read", file_path="x")))

    def test_reads_sql_file_given_to_client(self):
        self.write("dump.sql", "DROP TABLE users;\n")
        self.assertBlocked(self.run_hook(SQL, bash("psql -h localhost -f dump.sql")))
        self.assertBlocked(self.run_hook(SQL, bash("psql -h localhost < dump.sql")))
        self.write("ok.sql", "SELECT 1;\n")
        self.assertAllowed(self.run_hook(SQL, bash("psql -h localhost -f ok.sql")))

    def test_prod_connection_blocked(self):
        self.assertBlocked(self.run_hook(SQL, bash("psql -h prod-db.internal -c 'select 1'")))
        self.assertBlocked(self.run_hook(SQL, bash("psql postgres://u@db/production -c 'select 1'")))


class VerifyBeforeCommitTests(HookCase):
    crew = FAKE_OK

    def stage(self, rel, text="x = 1\n"):
        self.write(rel, text)
        sh(self.root, "git", "add", rel)

    def test_blocks_no_verify_variants(self):
        self.stage("a.py")
        for c in ["git commit --no-verify -m x", "git commit -n -m x", "git commit -nm x", "git commit -anm x",
                  "git -c core.hooksPath=/dev/null commit -m x", "SKIP=all git commit -m x", "HUSKY=0 git commit -m x",
                  "git add a.py && git commit --no-verify -m x"]:
            self.assertBlocked(self.run_hook(VBC, bash(c)), c)

    def test_blocks_on_main_and_release(self):
        for br in ("main", "master", "release/1.0"):
            sh(self.root, "git", "checkout", "-q", "-B", br)
            self.stage("a.py")
            self.assertBlocked(self.run_hook(VBC, bash("git commit -m x")), br)

    def test_auto_requires_agent_branch(self):
        sh(self.root, "git", "checkout", "-q", "-b", "feature/x")
        self.stage("a.py")
        self.assertBlocked(self.run_hook(VBC, bash("git commit -m x"), auto=True))
        self.assertAllowed(self.run_hook(VBC, bash("git commit -m x")))

    def test_blocks_nothing_staged(self):
        self.assertBlocked(self.run_hook(VBC, bash("git commit -m x")))

    def test_blocks_sensitive_files(self):
        for rel in (".env", "secrets/a.txt", "deploy.pem", "terraform.tfstate"):
            self.stage(rel, "A=1\n")
            self.assertBlocked(self.run_hook(VBC, bash("git commit -m x")), rel)
            sh(self.root, "git", "reset", "-q")
        self.write(".env", "A=1\n")
        self.assertBlocked(self.run_hook(VBC, bash("git add -A && git commit -m x")), "add -A kéo theo .env")
        self.assertBlocked(self.run_hook(VBC, bash("git add .env && git commit -m x")))

    def test_blocks_secret_in_diff(self):
        self.stage("a.py", f'K = "{fake_aws()}"\n')
        res = self.run_hook(VBC, bash("git commit -m x"))
        self.assertBlocked(res)
        self.assertNotIn(fake_aws(), res.stderr)

    def test_area_checks_use_configured_commands(self):
        self.stage("backend/app.py")
        self.assertAllowed(self.run_hook(VBC, bash("git commit -m x")))
        self.stage("frontend/a.ts")
        self.assertAllowed(self.run_hook(VBC, bash("git commit -m x")))

    def test_red_checks_block(self):
        self.crew = FAKE_RED
        Path(self.root, ".claude", "crew.json").parent.mkdir(exist_ok=True)
        Path(self.root, ".claude", "crew.json").write_text(json.dumps(FAKE_RED))
        for rel in ("backend/app.py", "frontend/a.ts", ".github/workflows/ci.yml"):
            self.stage(rel)
            res = self.run_hook(VBC, bash("git commit -m x"))
            self.assertBlocked(res, rel)
            sh(self.root, "git", "reset", "-q")
        self.stage("docs/readme.md", "hi\n")
        self.assertAllowed(self.run_hook(VBC, bash("git commit -m x")), "chỉ docs thì không cần lint/test")

    def test_missing_tool_blocks(self):
        Path(self.root, ".claude", "crew.json").write_text(json.dumps({"verify": {"backend_lint": [["no-such-tool-xyz"]]}}))
        self.stage("backend/app.py")
        res = self.run_hook(VBC, bash("git commit -m x"))
        self.assertBlocked(res)
        self.assertIn("chưa cài", res.stderr)

    def test_missing_gitleaks_blocks_commit(self):
        self.stage("a.py")
        res = self.run_hook(VBC, bash("git commit -m x"), env={"GUARDRAILS_CMD_GITLEAKS": "no-such-gitleaks-xyz"})
        self.assertBlocked(res)
        self.assertIn("gitleaks", res.stderr)

    def test_real_gitleaks_catches_what_builtin_scan_misses(self):
        import shutil
        self.assertTrue(shutil.which("gitleaks"), "gitleaks thật phải được cài trên máy chạy test")
        token = "npm_" + "aB3dE5gH7jK9mN1pQ3sT5vW7yZ9bC1dE3fG5"  # ghép lúc chạy; quy tắc npm-access-token của gitleaks
        self.stage("a.js", f'const t = "{token}";\n')
        res = self.run_hook(VBC, bash("git commit -m x"))
        self.assertBlocked(res)
        self.assertIn("gitleaks", res.stderr)
        self.assertNotIn(token, res.stderr)

    def test_non_commit_commands_ignored(self):
        self.assertAllowed(self.run_hook(VBC, bash("git status")))
        self.assertAllowed(self.run_hook(VBC, bash("ls && echo commit")))
        self.assertAllowed(self.run_hook(VBC, tool("Read", file_path="x")))


if __name__ == "__main__":
    unittest.main()
