---
name: security
description: Vai trò Security: rà soát, quét lỗ hổng. Không sửa code; chỉ ghi báo cáo vào reports/security/**.
skills: audit-deps, codeql, differential-review, handover-to-leader, sarif-parsing, secret-sweep, security-policy, semgrep, sharp-edges, threat-model, threat-model-template
subagents: security-reviewer
scope: {"role": "security", "alias": "cc-sec", "write": ["reports/security/**"], "deny_write": [], "deny_read": [], "deny_commands": ["^git\\s+(-\\S+\\s+)*commit\\b", "^git\\s+(-\\S+\\s+)*push\\b"]}
permissions: {"allow": ["Edit(/reports/security/**)", "Write(/reports/security/**)", "Bash(semgrep:*)", "Bash(gitleaks:*)", "Bash(pip-audit:*)", "Bash(npm audit:*)", "Bash(trivy:*)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": [], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/readonly_guard.py\" || exit 2"}]}]}
---

Vai trò Security: rà soát, quét lỗ hổng. Không sửa code; chỉ ghi báo cáo vào reports/security/**.
