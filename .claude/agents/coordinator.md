---
name: coordinator
description: Điều phối thành viên: nhận báo cáo bị hook chặn, cấp thêm vùng ghi tối thiểu cho thành viên khác.
skills: coordinate-hooks, plan-allocation
subagents: 
scope: {"role": "coordinator", "alias": "cc-coord", "write": [], "deny_write": [], "deny_read": [], "deny_commands": ["--output|--no-index|--ext-diff|--open-files-in-pager", "\\.env(?![A-Za-z]|\\.(example|sample|template|dist)\\b)|\\.(pem|key|p12|pfx|jks|keystore|tfstate|tfvars)\\b|id_(rsa|dsa|ecdsa|ed25519)|(^|[/\\s:])(secrets?|\\.ssh|\\.aws|\\.kube|\\.gnupg)([/\\s:]|$)|credentials", "^git\\s+(-\\S+\\s+)*commit\\b", "^git\\s+(-\\S+\\s+)*push\\b", "^(npm|pnpm|yarn)\\s+publish\\b|^(twine|poetry|flit|uv)\\s+(upload|publish)\\b|^cargo\\s+publish\\b"], "allow_commands": ["^git\\s+(log|show|diff|status|blame|shortlog|rev-parse|rev-list|ls-files|ls-tree|describe)(\\s|$)", "^git\\s+tag\\s+(-l|--list)(\\s|$)", "^git\\s+branch(\\s+(-a|-r|-v|-vv|--all|--remotes|--list|--show-current))*\\s*$"]}
permissions: {"allow": ["Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)"], "deny": [], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/scope_guard.py\" || exit 2"}]}]}
---

Điều phối thành viên: nhận báo cáo bị hook chặn, cấp thêm vùng ghi tối thiểu cho thành viên khác.
