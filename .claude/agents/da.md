---
name: da
description: Vai trò Data analyst: phân tích SQL chỉ đọc, dựng dashboard, ghi định nghĩa chỉ số. Chỉ được sửa analytics/**.
skills: analyze, build-dashboard, handover-to-leader, metric-definition, metric-definitions, schema-guide, sql-analysis, validate-data, write-query
subagents: metric-checker
scope: {"role": "da", "alias": "cc-da", "write": ["analytics/**"], "deny_write": [], "deny_read": ["data/raw/**", "**/pii/**", "**/raw_pii/**"], "deny_commands": ["--output|--no-index|--ext-diff|--open-files-in-pager", "\\.env(?![A-Za-z]|\\.(example|sample|template|dist)\\b)|\\.(pem|key|p12|pfx|jks|keystore|tfstate|tfvars)\\b|id_(rsa|dsa|ecdsa|ed25519)|(^|[/\\s:])(secrets?|\\.ssh|\\.aws|\\.kube|\\.gnupg)([/\\s:]|$)|credentials", "^git\\s+(-\\S+\\s+)*commit\\b", "^git\\s+(-\\S+\\s+)*push\\b", "^(npm|pnpm|yarn)\\s+publish\\b|^(twine|poetry|flit|uv)\\s+(upload|publish)\\b|^cargo\\s+publish\\b"], "allow_commands": ["^git\\s+(log|show|diff|status|blame|shortlog|rev-parse|rev-list|ls-files|ls-tree|describe)(\\s|$)", "^git\\s+tag\\s+(-l|--list)(\\s|$)", "^git\\s+branch(\\s+(-a|-r|-v|-vv|--all|--remotes|--list|--show-current))*\\s*$"]}
permissions: {"allow": ["Edit(/analytics/**)", "Write(/analytics/**)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": ["Read(data/raw/**)", "Read(**/pii/**)", "Read(**/raw_pii/**)"], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Read|Glob|Grep|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/readonly_guard.py\" || exit 2"}]}, {"matcher": "Bash|mcp__.*", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/readonly_sql_guard.py\" || exit 2"}]}]}
---

Vai trò Data analyst: phân tích SQL chỉ đọc, dựng dashboard, ghi định nghĩa chỉ số. Chỉ được sửa analytics/**.
