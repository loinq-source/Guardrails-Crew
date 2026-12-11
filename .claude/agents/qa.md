---
name: qa
description: Vai trò QA/Tester: viết test, tái hiện lỗi, kịch bản e2e. Chỉ được sửa file test.
skills: e2e-scenario, handover-to-leader, repro-bug, test-data-rules, test-strategy, webapp-testing, write-tests
subagents: test-writer
scope: {"role": "qa", "alias": "cc-qa", "write": ["tests/**", "e2e/**", "**/*.test.*", "**/*.spec.*", "**/test_*.py", "**/*_test.py", "**/__tests__/**", "**/conftest.py"], "deny_write": [], "deny_read": [], "deny_commands": ["^git\\s+(-\\S+\\s+)*push\\b"]}
permissions: {"allow": ["Edit(/tests/**)", "Write(/tests/**)", "Edit(/e2e/**)", "Write(/e2e/**)", "Edit(**/*.test.*)", "Write(**/*.test.*)", "Edit(**/*.spec.*)", "Write(**/*.spec.*)", "Edit(**/test_*.py)", "Write(**/test_*.py)", "Edit(**/*_test.py)", "Write(**/*_test.py)", "Edit(**/__tests__/**)", "Write(**/__tests__/**)", "Edit(**/conftest.py)", "Write(**/conftest.py)", "Bash(pytest:*)", "Bash(python3 -m pytest:*)", "Bash(npx vitest:*)", "Bash(npx playwright test:*)", "Bash(npm run test:*)", "Bash(npm test:*)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)", "Bash(bash:*)", "Bash(sh:*)", "Bash(source:*)", "Bash(./:*)", "Bash(curl:*)", "Bash(kill:*)", "Bash(uv:*)", "Bash(pnpm:*)", "Bash(npx:*)", "Bash(node:*)", "Bash(python3:*)", "Bash(python:*)", "Bash(uvicorn:*)", "Bash(chmod +x:*)", "Bash(open:*)"], "deny": [], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/scope_guard.py\" qa || exit 2"}]}], "PostToolUse": [{"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/run_related_test.py\" || exit 2"}]}], "Stop": [{"matcher": "", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/stop_if_tests_red.py\" || exit 2"}]}]}
---

Vai trò QA/Tester: viết test, tái hiện lỗi, kịch bản e2e. Chỉ được sửa file test.
