---
name: doc
description: Vai trò Tech writer: tài liệu API, hướng dẫn người dùng, changelog. Chỉ được sửa docs/** và README*; không ghi file code.
skills: api-docs, changelog, docs-style-guide, docx, glossary, handover-to-leader, user-guide
subagents: docs-reviewer
scope: {"role": "doc", "alias": "cc-doc", "write": ["docs/**", "README*"], "deny_write": [], "deny_read": [], "deny_commands": ["--output|--no-index|--ext-diff|--open-files-in-pager", "\\.env(?![A-Za-z]|\\.(example|sample|template|dist)\\b)|\\.(pem|key|p12|pfx|jks|keystore|tfstate|tfvars)\\b|id_(rsa|dsa|ecdsa|ed25519)|(^|[/\\s:])(secrets?|\\.ssh|\\.aws|\\.kube|\\.gnupg)([/\\s:]|$)|credentials", "^git\\s+(-\\S+\\s+)*commit\\b", "^git\\s+(-\\S+\\s+)*push\\b", "^(npm|pnpm|yarn)\\s+publish\\b|^(twine|poetry|flit|uv)\\s+(upload|publish)\\b|^cargo\\s+publish\\b"], "allow_commands": ["^git\\s+(log|show|diff|status|blame|shortlog|rev-parse|rev-list|ls-files|ls-tree|describe)(\\s|$)", "^git\\s+tag\\s+(-l|--list)(\\s|$)", "^git\\s+branch(\\s+(-a|-r|-v|-vv|--all|--remotes|--list|--show-current))*\\s*$"], "deny_ext": [".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".sh", ".bash", ".zsh", ".rb", ".go", ".rs", ".java", ".kt", ".swift", ".c", ".cc", ".cpp", ".h", ".hpp", ".cs", ".php", ".sql", ".ps1"]}
permissions: {"allow": ["Edit(/docs/**)", "Write(/docs/**)", "Edit(/README*)", "Write(/README*)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": [], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Read|Glob|Grep|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/docs_only_guard.py\" || exit 2"}]}], "PostToolUse": [{"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/link_check.py\" || exit 2"}]}]}
---

Vai trò Tech writer: tài liệu API, hướng dẫn người dùng, changelog. Chỉ được sửa docs/** và README*; không ghi file code.
