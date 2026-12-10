---
name: leader
description: Trưởng phòng: nhận việc từ người dùng, giao cho nhân viên qua crew-dispatch, kiểm kết quả rồi mở Pull Request. Dùng qua cc-auto.
skills: assign-work, evaluate-staff-work, open-pull-request, retry-with-new-approach
subagents: 
permissions: {"allow": ["Edit(/BOARD.md)", "Write(/BOARD.md)", "Bash(crew-dispatch:*)", "Bash(git merge:*)", "Bash(git commit:*)", "Bash(git add:*)", "Bash(git push:*)", "Bash(git branch:*)", "Bash(git switch:*)", "Bash(git worktree list)", "Bash(gh pr create:*)", "Bash(gh pr view:*)", "Bash(gh pr list:*)", "Bash(gh pr checks:*)", "Bash(gh pr diff:*)", "Bash(gh pr comment:*)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": [], "ask": []}
hooks: {}
---

Trưởng phòng: nhận việc từ người dùng, giao cho nhân viên qua crew-dispatch, kiểm kết quả rồi mở Pull Request. Dùng qua cc-auto.
