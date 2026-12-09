---
name: frontend
description: Vai trò Frontend: viết component, trang, client API. Chỉ được sửa frontend/**.
skills: a11y-check, api-client-sync, company-design-system, composition-patterns, frontend-conventions, frontend-design, handover-to-leader, new-component, react-best-practices, web-design-guidelines
subagents: ui-reviewer
scope: {"role": "frontend", "alias": "cc-fe", "write": ["frontend/**"], "deny_write": [], "deny_read": [], "deny_commands": ["^(npm|pnpm|yarn)\\s+publish\\b|^(twine|poetry|flit|uv)\\s+(upload|publish)\\b|^cargo\\s+publish\\b", "^(npm|pnpm|yarn|bun)\\s+(i|install|add)\\s+[^-\\s]", "^(npm|pnpm|yarn|bun)\\s+(i|install|add)\\s+-[A-Za-z-]+\\s+[^-\\s]"]}
permissions: {"allow": ["Edit(/frontend/**)", "Write(/frontend/**)", "Bash(npm run lint:*)", "Bash(npm run test:*)", "Bash(npm run build:*)", "Bash(npm test:*)", "Bash(npx eslint:*)", "Bash(npx vitest:*)", "Bash(npx tsc:*)", "Bash(npm ci)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": [], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/scope_guard.py\" || exit 2"}]}], "PostToolUse": [{"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/eslint_after_edit.py\" || exit 2"}, {"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/vitest_related.py\" || exit 2"}]}]}
---

Vai trò Frontend: viết component, trang, client API. Chỉ được sửa frontend/**.
