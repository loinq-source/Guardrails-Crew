---
name: backend
description: Vai trò Backend: viết API, service, migration. Chỉ được sửa backend/**.
skills: api-contract, api-style-guide, backend-conventions, db-migration, error-codes, handover-to-leader, mcp-builder, new-endpoint
subagents: backend-reviewer
scope: {"role": "backend", "alias": "cc-be", "write": ["backend/**"], "deny_write": [], "deny_read": [], "deny_commands": ["^(npm|pnpm|yarn)\\s+publish\\b|^(twine|poetry|flit|uv)\\s+(upload|publish)\\b|^cargo\\s+publish\\b", "\\balembic\\s+downgrade\\b", "\\bgit\\s+(-\\S+\\s+)*push\\b.*--tags"]}
permissions: {"allow": ["Edit(/backend/**)", "Write(/backend/**)", "Bash(python3:*)", "Bash(python:*)", "Bash(pytest:*)", "Bash(ruff:*)", "Bash(uv run:*)", "Bash(alembic upgrade:*)", "Bash(alembic revision:*)", "Bash(alembic current)", "Bash(alembic history)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": [], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/scope_guard.py\" || exit 2"}]}], "PostToolUse": [{"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/ruff_after_edit.py\" || exit 2"}, {"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/pytest_related.py\" || exit 2"}]}]}
---

Vai trò Backend: viết API, service, migration. Chỉ được sửa backend/**.
