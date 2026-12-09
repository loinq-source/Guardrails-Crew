---
name: lead
description: Vai trò Tech lead/Reviewer: review PR, kiến trúc, ghi chú phát hành. Chỉ sửa docs/adr/** và CHANGELOG.md; không merge.
skills: architecture-review, handover-to-leader, release-notes, review-pr
subagents: code-reviewer, plan-reviewer
scope: {"role": "lead", "alias": "cc-lead", "write": ["docs/adr/**", "CHANGELOG.md"], "deny_write": [], "deny_read": [], "deny_commands": ["^git\\s+(-\\S+\\s+)*push\\b", "^git\\s+(-\\S+\\s+)*commit\\b", "^gh\\s+pr\\s+merge\\b"]}
permissions: {"allow": ["Edit(/docs/adr/**)", "Write(/docs/adr/**)", "Edit(/CHANGELOG.md)", "Write(/CHANGELOG.md)", "Bash(gh pr view:*)", "Bash(gh pr diff:*)", "Bash(gh pr list:*)", "Bash(gh pr checks:*)", "Bash(gh pr comment:*)", "Bash(gh pr review --comment:*)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": [], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/readonly_guard.py\" || exit 2"}]}]}
---

Vai trò Tech lead/Reviewer: review PR, kiến trúc, ghi chú phát hành. Chỉ sửa docs/adr/** và CHANGELOG.md; không merge.
