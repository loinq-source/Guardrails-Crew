---
name: pm
description: Vai trò PM / Scrum master: báo cáo sprint, tóm tắt standup, nhật ký rủi ro. Chỉ được sửa docs/reports/**.
skills: definition-of-done, handover-to-leader, risk-log, sprint-report, standup-summary
subagents: report-checker
scope: {"role": "pm", "alias": "cc-pm", "write": ["docs/reports/**"], "deny_write": [], "deny_read": [], "deny_commands": ["--output|--no-index|--ext-diff|--open-files-in-pager", "\\.env(?![A-Za-z]|\\.(example|sample|template|dist)\\b)|\\.(pem|key|p12|pfx|jks|keystore|tfstate|tfvars)\\b|id_(rsa|dsa|ecdsa|ed25519)|(^|[/\\s:])(secrets?|\\.ssh|\\.aws|\\.kube|\\.gnupg)([/\\s:]|$)|credentials", "^git\\s+(-\\S+\\s+)*commit\\b", "^git\\s+(-\\S+\\s+)*push\\b", "^(npm|pnpm|yarn)\\s+publish\\b|^(twine|poetry|flit|uv)\\s+(upload|publish)\\b|^cargo\\s+publish\\b"], "allow_commands": ["^git\\s+(log|show|diff|status|blame|shortlog|rev-parse|rev-list|ls-files|ls-tree|describe)(\\s|$)", "^git\\s+tag\\s+(-l|--list)(\\s|$)", "^git\\s+branch(\\s+(-a|-r|-v|-vv|--all|--remotes|--list|--show-current))*\\s*$"]}
permissions: {"allow": ["Edit(/docs/reports/**)", "Write(/docs/reports/**)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": [], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Read|Glob|Grep|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/readonly_guard.py\" || exit 2"}]}]}
---

Vai trò PM / Scrum master: báo cáo sprint, tóm tắt standup, nhật ký rủi ro. Chỉ được sửa docs/reports/**.
