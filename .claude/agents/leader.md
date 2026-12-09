---
name: leader
description: Trưởng phòng: nhận việc từ người dùng, giao cho nhân viên qua crew-dispatch, kiểm kết quả rồi mở Pull Request. Dùng qua cc-auto.
skills: assign-work, evaluate-staff-work, open-pull-request, retry-with-new-approach
subagents: 
scope: {"role": "dept-leader", "alias": "cc-auto", "write": ["BOARD.md"], "deny_write": [], "deny_read": [], "deny_commands": ["^(npm|pnpm|yarn)\\s+publish\\b|^(twine|poetry|flit|uv)\\s+(upload|publish)\\b|^cargo\\s+publish\\b", "^gh\\b.*\\bpr\\s+merge\\b", "^git\\s+(-\\S+\\s+)*push\\b.*--(follow-)?tags"], "require_review": ["^git\\s+(-\\S+\\s+)*merge\\b(?!.*--abort)", "^gh\\b.*\\bpr\\s+create\\b"]}
permissions: {"allow": ["Edit(/BOARD.md)", "Write(/BOARD.md)", "Bash(crew-dispatch:*)", "Bash(git merge:*)", "Bash(git commit:*)", "Bash(git add:*)", "Bash(git push:*)", "Bash(git branch:*)", "Bash(git switch:*)", "Bash(git worktree list)", "Bash(gh pr create:*)", "Bash(gh pr view:*)", "Bash(gh pr list:*)", "Bash(gh pr checks:*)", "Bash(gh pr diff:*)", "Bash(gh pr comment:*)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": [], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/scope_guard.py\" || exit 2"}]}]}
---

Trưởng phòng: nhận việc từ người dùng, giao cho nhân viên qua crew-dispatch, kiểm kết quả rồi mở Pull Request. Dùng qua cc-auto.
