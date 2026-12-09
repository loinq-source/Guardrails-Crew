---
name: cs
description: Vai trò Support / CS: phân loại ticket, tra lỗi đã biết, soạn câu trả lời. Không ghi repo; dữ liệu cá nhân bị che.
skills: handover-to-leader, known-issues-lookup, reply-draft, triage-ticket
subagents: triage-agent
scope: {"role": "cs", "alias": "cc-cs", "write": [], "deny_write": [], "deny_read": ["data/raw/**", "**/pii/**", "**/raw_pii/**", "**/exports/**", "**/*.csv", "**/*.sqlite", "**/*.sqlite3", "**/*.db", "**/dump*.sql"], "deny_commands": ["--output|--no-index|--ext-diff|--open-files-in-pager", "\\.env(?![A-Za-z]|\\.(example|sample|template|dist)\\b)|\\.(pem|key|p12|pfx|jks|keystore|tfstate|tfvars)\\b|id_(rsa|dsa|ecdsa|ed25519)|(^|[/\\s:])(secrets?|\\.ssh|\\.aws|\\.kube|\\.gnupg)([/\\s:]|$)|credentials", "^git\\s+(-\\S+\\s+)*commit\\b", "^git\\s+(-\\S+\\s+)*push\\b", "^(npm|pnpm|yarn)\\s+publish\\b|^(twine|poetry|flit|uv)\\s+(upload|publish)\\b|^cargo\\s+publish\\b"], "allow_commands": ["^git\\s+(log|show|diff|status|blame|shortlog|rev-parse|rev-list|ls-files|ls-tree|describe)(\\s|$)", "^git\\s+tag\\s+(-l|--list)(\\s|$)", "^git\\s+branch(\\s+(-a|-r|-v|-vv|--all|--remotes|--list|--show-current))*\\s*$"]}
permissions: {"allow": ["Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": ["Read(data/raw/**)", "Read(**/pii/**)", "Read(**/raw_pii/**)", "Read(**/exports/**)", "Read(**/*.csv)", "Read(**/*.sqlite)", "Read(**/*.sqlite3)", "Read(**/*.db)", "Read(**/dump*.sql)"], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Read|Glob|Grep|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/readonly_guard.py\" || exit 2"}]}], "PostToolUse": [{"matcher": "Read|Grep|Glob|Bash|mcp__.*", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/pii_guard.py\" || exit 2"}]}]}
---

Vai trò Support / CS: phân loại ticket, tra lỗi đã biết, soạn câu trả lời. Không ghi repo; dữ liệu cá nhân bị che.
