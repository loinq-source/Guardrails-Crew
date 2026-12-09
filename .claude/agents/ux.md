---
name: ux
description: Vai trò UI/UX Designer: review thiết kế, đồng bộ token, viết ux-copy. Chỉ được sửa frontend/src/styles/** và design/**.
skills: company-design-system, design-review, design-tokens-sync, frontend-design, handover-to-leader, ux-copy, visual-qa, web-design-guidelines
subagents: ux-reviewer
scope: {"role": "ux", "alias": "cc-ux", "write": ["frontend/src/styles/**", "design/**"], "deny_write": [], "deny_read": [], "deny_commands": ["--output|--no-index|--ext-diff|--open-files-in-pager", "\\.env(?![A-Za-z]|\\.(example|sample|template|dist)\\b)|\\.(pem|key|p12|pfx|jks|keystore|tfstate|tfvars)\\b|id_(rsa|dsa|ecdsa|ed25519)|(^|[/\\s:])(secrets?|\\.ssh|\\.aws|\\.kube|\\.gnupg)([/\\s:]|$)|credentials", "^git\\s+(-\\S+\\s+)*commit\\b", "^git\\s+(-\\S+\\s+)*push\\b", "^(npm|pnpm|yarn)\\s+publish\\b|^(twine|poetry|flit|uv)\\s+(upload|publish)\\b|^cargo\\s+publish\\b"], "allow_commands": ["^git\\s+(log|show|diff|status|blame|shortlog|rev-parse|rev-list|ls-files|ls-tree|describe)(\\s|$)", "^git\\s+tag\\s+(-l|--list)(\\s|$)", "^git\\s+branch(\\s+(-a|-r|-v|-vv|--all|--remotes|--list|--show-current))*\\s*$"]}
permissions: {"allow": ["Edit(/frontend/src/styles/**)", "Write(/frontend/src/styles/**)", "Edit(/design/**)", "Write(/design/**)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": [], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Read|Glob|Grep|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/readonly_guard.py\" || exit 2"}]}], "PostToolUse": [{"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/token_validate.py\" || exit 2"}]}]}
---

Vai trò UI/UX Designer: review thiết kế, đồng bộ token, viết ux-copy. Chỉ được sửa frontend/src/styles/** và design/**.
