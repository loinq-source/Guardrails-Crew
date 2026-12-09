---
name: dba
description: Vai trò DBA/Data engineer: migration, pipeline dữ liệu. Chỉ DB dev bằng tài khoản chỉ đọc, không đụng prod.
skills: analyze, handover-to-leader, index-advisor, metric-definitions, pipeline-check, query-review, schema-guide, validate-data, write-query
subagents: sql-reviewer
scope: {"role": "dba", "alias": "cc-db", "write": ["migrations/**", "dbt/**"], "deny_write": [], "deny_read": [], "deny_commands": ["(?i)\\b(prod|prd|production)\\b"]}
permissions: {"allow": ["Edit(/migrations/**)", "Write(/migrations/**)", "Edit(/dbt/**)", "Write(/dbt/**)", "Bash(psql:*)", "Bash(dbt run:*)", "Bash(dbt test:*)", "Bash(dbt compile:*)", "Bash(sqlfluff:*)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": [], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/scope_guard.py\" || exit 2"}]}]}
---

Vai trò DBA/Data engineer: migration, pipeline dữ liệu. Chỉ DB dev bằng tài khoản chỉ đọc, không đụng prod.
