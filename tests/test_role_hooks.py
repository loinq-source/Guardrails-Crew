import os
import stat
import unittest
from pathlib import Path

from harness import HookCase, PLUGINS, bash, post, sh, tool


def hook(role, name):
    return PLUGINS / f"role-{role}" / "hooks" / f"{name}.py"


class FakeToolMixin:
    """Công cụ giả ghi lại đối số và trả mã thoát theo FAKE_RC (cho test không cần cài pytest/eslint thật)."""

    def fake(self, rc=0):
        path = Path(self.root, "fake-tool.sh")
        path.write_text('#!/bin/sh\necho "$@" >> "$FAKE_LOG"\nexit ${FAKE_RC:-0}\n')
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
        self.log = Path(self.root, "fake.log")
        return {"FAKE_RC": str(rc), "FAKE_LOG": str(self.log)}, str(path)


def p(root, rel):
    return os.path.join(root, rel)


class ScopeTests(HookCase):
    def check(self, role, name, allowed, blocked):
        script = hook(role, name)
        for ev in allowed:
            self.assertAllowed(self.run_hook(script, ev), f"{role}: {ev['tool_input']}")
        for ev in blocked:
            self.assertBlocked(self.run_hook(script, ev), f"{role}: {ev['tool_input']}")

    def edit(self, rel, name="Edit"):
        return tool(name, file_path=p(self.root, rel))

    def test_backend(self):
        self.check("backend", "scope-guard",
                   [self.edit("backend/app/a.py"), self.edit("QUESTIONS.md"), bash("touch backend/x.py"), bash("pytest -q"),
                    bash("alembic upgrade head")],
                   [self.edit("frontend/a.ts"), self.edit(".github/workflows/ci.yml"), self.edit("mobile/a.kt", "Write"),
                    self.edit("infra/main.tf"), bash("sed -i s/a/b/ frontend/x.ts"), bash("echo x > frontend/x"),
                    bash("rm infra/main.tf"), bash("tee .github/workflows/x.yml < x"), bash("alembic downgrade -1"),
                    bash("twine upload dist/*"), bash("poetry publish"), bash("npm publish")])

    def test_frontend(self):
        self.check("frontend", "scope-guard",
                   [self.edit("frontend/src/a.tsx"), bash("npm ci"), bash("npm install"), bash("npm run build"), bash("npm test")],
                   [self.edit("backend/a.py"), self.edit(".github/workflows/x.yml"), bash("npm install lodash"),
                    bash("npm i -D left-pad"), bash("pnpm add zod"), bash("yarn add x"), bash("npm publish")])

    def test_mobile(self):
        self.check("mobile", "scope-guard",
                   [self.edit("mobile/ios/A.swift"), bash("fastlane beta"), bash("swiftlint lint")],
                   [self.edit("backend/a.py"), self.edit("frontend/a.ts"), tool("Read", file_path=p(self.root, "mobile/signing/x.txt")),
                    bash("cat mobile/signing/profile.txt"), bash("fastlane release"), bash("fastlane deliver"),
                    bash("xcrun altool --upload-app -f a.ipa"), bash("./gradlew publishRelease")])

    def test_qa(self):
        self.check("qa", "qa-scope-guard",
                   [self.edit("tests/test_a.py"), self.edit("e2e/login.spec.ts"), self.edit("backend/tests/test_x.py"),
                    self.edit("frontend/src/a.test.tsx"), self.edit("pkg/x_test.py"), bash("pytest -q")],
                   [self.edit("backend/app/main.py"), self.edit("frontend/src/a.ts"), self.edit(".github/workflows/x.yml"),
                    self.edit("README.md"), bash("git push origin agent/x"), bash("echo x > backend/app/a.py"),
                    bash("sed -i s/a/b/ backend/app/a.py")])

    def test_devops(self):
        self.check("devops", "scope-guard",
                   [self.edit(".github/workflows/ci.yml"), self.edit("infra/main.tf"), self.edit("Dockerfile"),
                    self.edit("services/api/Dockerfile.prod"), bash("terraform plan"), bash("kubectl get pods"),
                    bash("actionlint"), bash("docker build .")],
                   [self.edit("backend/a.py"), self.edit("frontend/a.ts"), bash("terraform apply"), bash("terraform destroy"),
                    bash("tofu apply -auto-approve"), bash("kubectl delete pod x"), bash("kubectl -n a delete deploy x"),
                    bash("helm uninstall x"), tool("Read", file_path=p(self.root, "infra/prod.tfvars")),
                    bash("cat infra/prod.tfvars")])

    def test_security_is_readonly(self):
        self.check("security", "readonly-guard",
                   [self.edit("reports/security/r.md", "Write"), bash("semgrep --config auto ."), bash("echo x > reports/security/a.md"),
                    bash("gitleaks git"), bash("git log")],
                   [self.edit("backend/a.py"), self.edit("README.md"), bash("git commit -m x"), bash("git push"),
                    bash("echo x > a.py"), bash("git checkout main"), bash("rm backend/a.py"), bash("sed -i s/a/b/ a.py"),
                    bash("git -C . commit -m x")])

    def test_lead_cannot_merge_or_write_code(self):
        self.check("lead", "readonly-guard",
                   [self.edit("docs/adr/0001-x.md", "Write"), self.edit("CHANGELOG.md"), bash("gh pr view 3"), bash("gh pr diff 3")],
                   [self.edit("backend/a.py"), self.edit("frontend/a.ts"), bash("gh pr merge 3"), bash("git push"),
                    bash("git commit -m x"), bash("echo x > backend/a.py")])

    def test_dba(self):
        self.check("dba", "scope-guard",
                   [self.edit("migrations/001_add.sql", "Write"), self.edit("dbt/models/a.sql"), bash("dbt test --target dev")],
                   [self.edit("backend/a.py"), bash("psql -h prod-db.internal -c 'select 1'"), bash("dbt run --target prod")])

    def test_missing_scope_file_blocks(self):
        import shutil, tempfile
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(PLUGINS / "role-backend", Path(d, "role-backend"))
            os.remove(Path(d, "role-backend", "scope.json"))
            res = self.run_hook(Path(d, "role-backend", "hooks", "scope-guard.py"), self.edit("backend/a.py"))
            self.assertBlocked(res)


class RuffTests(HookCase):
    HOOK = hook("backend", "ruff-after-edit")

    def test_autofixes_and_passes(self):
        self.write("backend/a.py", "import os\nx = 1\n")
        self.assertAllowed(self.run_hook(self.HOOK, post("Edit", file_path=p(self.root, "backend/a.py"))))
        self.assertNotIn("import os", Path(self.root, "backend/a.py").read_text())

    def test_unfixable_error_blocks(self):
        self.write("backend/b.py", "x = undefined_name\n")
        self.assertBlocked(self.run_hook(self.HOOK, post("Write", file_path=p(self.root, "backend/b.py"))))

    def test_ignores_other_areas_and_files(self):
        self.write("frontend/c.py", "x = undefined_name\n")
        self.write("backend/d.txt", "not python")
        self.assertAllowed(self.run_hook(self.HOOK, post("Edit", file_path=p(self.root, "frontend/c.py"))))
        self.assertAllowed(self.run_hook(self.HOOK, post("Edit", file_path=p(self.root, "backend/d.txt"))))

    def test_missing_ruff_blocks(self):
        self.write("backend/a.py", "x = 1\n")
        res = self.run_hook(self.HOOK, post("Edit", file_path=p(self.root, "backend/a.py")), env={"GUARDRAILS_CMD_RUFF": "no-such-ruff-xyz"})
        self.assertBlocked(res)


class PytestRelatedTests(HookCase, FakeToolMixin):
    HOOK = hook("backend", "pytest-related")

    def test_runs_related_test_and_blocks_on_red(self):
        env, tool_path = self.fake(rc=1)
        env["GUARDRAILS_CMD_PYTEST"] = tool_path
        self.write("backend/app/billing.py", "x=1\n")
        self.write("backend/tests/test_billing.py", "def test_a(): pass\n")
        res = self.run_hook(self.HOOK, post("Edit", file_path=p(self.root, "backend/app/billing.py")), env=env)
        self.assertBlocked(res)
        self.assertIn("backend/tests/test_billing.py", self.log.read_text())

    def test_green_passes_and_no_test_passes(self):
        env, tool_path = self.fake(rc=0)
        env["GUARDRAILS_CMD_PYTEST"] = tool_path
        self.write("backend/app/billing.py", "x=1\n")
        self.write("backend/tests/test_billing.py", "")
        self.assertAllowed(self.run_hook(self.HOOK, post("Edit", file_path=p(self.root, "backend/app/billing.py")), env=env))
        self.write("backend/app/other.py", "x=1\n")
        self.assertAllowed(self.run_hook(self.HOOK, post("Edit", file_path=p(self.root, "backend/app/other.py")), env=env))


class FrontendMobileHooksTests(HookCase, FakeToolMixin):
    def test_eslint(self):
        h = hook("frontend", "eslint-after-edit")
        env, tp = self.fake(rc=1)
        env["GUARDRAILS_CMD_ESLINT"] = tp
        self.write("frontend/src/a.ts", "x")
        self.assertBlocked(self.run_hook(h, post("Edit", file_path=p(self.root, "frontend/src/a.ts")), env=env))
        env, tp = self.fake(rc=0)
        env["GUARDRAILS_CMD_ESLINT"] = tp
        self.assertAllowed(self.run_hook(h, post("Edit", file_path=p(self.root, "frontend/src/a.ts")), env=env))
        self.assertAllowed(self.run_hook(h, post("Edit", file_path=p(self.root, "frontend/README.md")), env=env))

    def test_vitest(self):
        h = hook("frontend", "vitest-related")
        env, tp = self.fake(rc=1)
        env["GUARDRAILS_CMD_VITEST"] = tp
        self.write("frontend/src/a.tsx", "x")
        self.assertBlocked(self.run_hook(h, post("Write", file_path=p(self.root, "frontend/src/a.tsx")), env=env))
        self.assertIn("src/a.tsx", self.log.read_text())
        env["FAKE_RC"] = "0"
        self.assertAllowed(self.run_hook(h, post("Write", file_path=p(self.root, "frontend/src/a.tsx")), env=env))

    def test_mobile_lint(self):
        h = hook("mobile", "mobile-lint")
        env, tp = self.fake(rc=1)
        env.update({"GUARDRAILS_CMD_SWIFTLINT": tp, "GUARDRAILS_CMD_KTLINT": tp})
        self.write("mobile/ios/A.swift", "x")
        self.write("mobile/android/A.kt", "x")
        self.assertBlocked(self.run_hook(h, post("Edit", file_path=p(self.root, "mobile/ios/A.swift")), env=env))
        self.assertBlocked(self.run_hook(h, post("Edit", file_path=p(self.root, "mobile/android/A.kt")), env=env))
        env["FAKE_RC"] = "0"
        self.assertAllowed(self.run_hook(h, post("Edit", file_path=p(self.root, "mobile/ios/A.swift")), env=env))
        self.assertAllowed(self.run_hook(h, post("Edit", file_path=p(self.root, "mobile/Info.plist")), env=env))


class QaHooksTests(HookCase, FakeToolMixin):
    def test_run_related_test(self):
        h = hook("qa", "run-related-test")
        env, tp = self.fake(rc=1)
        env["GUARDRAILS_CMD_PYTEST"] = tp
        self.write("tests/test_a.py", "x")
        self.assertBlocked(self.run_hook(h, post("Write", file_path=p(self.root, "tests/test_a.py")), env=env))
        self.assertIn("tests/test_a.py", self.log.read_text())
        env["FAKE_RC"] = "0"
        self.assertAllowed(self.run_hook(h, post("Write", file_path=p(self.root, "tests/test_a.py")), env=env))
        self.assertAllowed(self.run_hook(h, post("Write", file_path=p(self.root, "backend/app.py")), env=env))

    def test_stop_if_tests_red(self):
        h = hook("qa", "stop-if-tests-red")
        env, tp = self.fake(rc=1)
        env["GUARDRAILS_CMD_PYTEST"] = tp
        stop = {"hook_event_name": "Stop"}
        self.assertAllowed(self.run_hook(h, stop, env=env), "chưa đổi test nào")
        self.write("tests/test_a.py", "x")
        self.assertBlocked(self.run_hook(h, stop, env=env))
        env["FAKE_RC"] = "0"
        self.assertAllowed(self.run_hook(h, stop, env=env))


class DevopsHooksTests(HookCase, FakeToolMixin):
    PIN = hook("devops", "require-sha-pin")
    SHA = "a" * 40

    def wf(self, uses, name="Write", path=".github/workflows/ci.yml"):
        body = f"jobs:\n  b:\n    steps:\n      - uses: {uses}\n"
        key = "content" if name == "Write" else "new_string"
        return tool(name, file_path=p(self.root, path), **{key: body})

    def test_sha_pin(self):
        for bad in ["actions/checkout@v4", "actions/checkout@main", "actions/checkout", "actions/checkout@abc123",
                    "docker://alpine:3.19", "owner/repo/sub@v1"]:
            self.assertBlocked(self.run_hook(self.PIN, self.wf(bad)), bad)
            self.assertBlocked(self.run_hook(self.PIN, self.wf(bad, "Edit")), bad + " (Edit)")
        for good in [f"actions/checkout@{self.SHA} # v4.2.2", f"owner/repo/sub@{self.SHA}", "./.github/actions/local",
                     "docker://alpine@sha256:" + "b" * 64]:
            self.assertAllowed(self.run_hook(self.PIN, self.wf(good)), good)

    def test_sha_pin_multiedit_and_other_files(self):
        ev = tool("MultiEdit", file_path=p(self.root, ".github/workflows/ci.yml"),
                  edits=[{"old_string": "a", "new_string": "- uses: actions/cache@v3"}])
        self.assertBlocked(self.run_hook(self.PIN, ev))
        self.assertAllowed(self.run_hook(self.PIN, self.wf("actions/checkout@v4", path="docs/example.yml")))

    def test_workflow_lint(self):
        h = hook("devops", "workflow-lint")
        env, tp = self.fake(rc=1)
        env.update({"GUARDRAILS_CMD_ACTIONLINT": tp, "GUARDRAILS_CMD_ZIZMOR": tp})
        self.write(".github/workflows/ci.yml", "x")
        self.assertBlocked(self.run_hook(h, post("Edit", file_path=p(self.root, ".github/workflows/ci.yml")), env=env))
        env["FAKE_RC"] = "0"
        self.assertAllowed(self.run_hook(h, post("Edit", file_path=p(self.root, ".github/workflows/ci.yml")), env=env))
        self.assertAllowed(self.run_hook(h, post("Edit", file_path=p(self.root, "infra/main.tf")), env=env))

    def test_block_prod_cmd(self):
        h = hook("devops", "block-prod-cmd")
        for c in ["terraform apply", "terraform destroy -auto-approve", "kubectl delete pod x", "kubectl --context prod apply -f x.yaml",
                  "helm upgrade app . -n production", "gh workflow run deploy.yml -f env=prod", "aws s3 rm s3://prod-bucket --recursive",
                  "docker push registry/app:prod", "ls && kubectl -n staging delete pod x", "pulumi up", "helm uninstall x"]:
            self.assertBlocked(self.run_hook(h, bash(c)), c)
        for c in ["terraform plan", "kubectl get pods", "kubectl apply -f x.yaml --context staging", "git log --grep prod",
                  "terraform validate", "echo production ready", "docker build -t app:dev ."]:
            self.assertAllowed(self.run_hook(h, bash(c)), c)


class DbaHooksTests(HookCase):
    H = hook("dba", "block-destructive-sql")

    def test_blocks_destructive(self):
        for sql in ["DROP TABLE users", "drop database app", "DROP SCHEMA public CASCADE", "TRUNCATE users", "truncate table a",
                    "DELETE FROM users", "delete from users;", "UPDATE users SET a = 1", "ALTER TABLE users DROP COLUMN email",
                    "select 1; delete from t", "/* where */ delete from t", "-- where\nDELETE FROM t", "DELETE FROM t -- where x"]:
            self.assertBlocked(self.run_hook(self.H, bash(f'psql -h localhost -c "{sql}"')), sql)
            self.assertBlocked(self.run_hook(self.H, tool("mcp__pg__query", query=sql)), "mcp " + sql)

    def test_allows_safe(self):
        for sql in ["SELECT * FROM users LIMIT 5", "DELETE FROM users WHERE id = 1", "UPDATE users SET a=1 WHERE id=2",
                    "EXPLAIN SELECT 1", "ALTER TABLE users ADD COLUMN x int", "select 'drop table x'"]:
            self.assertAllowed(self.run_hook(self.H, bash(f'psql -h localhost -c "{sql}"')), sql)
        self.assertAllowed(self.run_hook(self.H, bash("ls -la")))
        self.assertAllowed(self.run_hook(self.H, tool("Read", file_path="x")))

    def test_reads_sql_file_given_to_client(self):
        self.write("dump.sql", "DROP TABLE users;\n")
        self.assertBlocked(self.run_hook(self.H, bash("psql -h localhost -f dump.sql")))
        self.assertBlocked(self.run_hook(self.H, bash("psql -h localhost < dump.sql")))
        self.write("ok.sql", "SELECT 1;\n")
        self.assertAllowed(self.run_hook(self.H, bash("psql -h localhost -f ok.sql")))

    def test_prod_connection_blocked(self):
        self.assertBlocked(self.run_hook(self.H, bash("psql -h prod-db.internal -c 'select 1'")))
        self.assertBlocked(self.run_hook(self.H, bash("psql postgres://u@db/production -c 'select 1'")))


if __name__ == "__main__":
    unittest.main()
