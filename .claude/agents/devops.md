---
name: devops
description: Vai trò DevOps/SRE: workflow CI, hạ tầng, Dockerfile. Chỉ xem trước thay đổi hạ tầng, không áp dụng.
skills: action-pinning-policy, bump-action, deploy-process, dockerfile-review, handover-to-leader, incident-runbook
subagents: infra-reviewer
scope: {"role": "devops", "alias": "cc-ops", "write": [".github/**", "infra/**", "**/Dockerfile*"], "deny_write": [], "deny_read": ["**/*.tfvars", "**/*.tfvars.json", "infra/**/secrets/**"], "deny_commands": ["^(terraform|tofu)\\s+(.*\\s)?(apply|destroy|import|state\\s+(rm|mv))\\b", "^pulumi\\s+(up|destroy)\\b", "^kubectl\\s+(.*\\s)?delete\\b", "^helm\\s+(.*\\s)?(uninstall|delete)\\b", "^(npm|pnpm|yarn)\\s+publish\\b|^(twine|poetry|flit|uv)\\s+(upload|publish)\\b|^cargo\\s+publish\\b"]}
permissions: {"allow": ["Edit(/.github/**)", "Write(/.github/**)", "Edit(/infra/**)", "Write(/infra/**)", "Edit(**/Dockerfile*)", "Write(**/Dockerfile*)", "Bash(actionlint:*)", "Bash(zizmor:*)", "Bash(terraform plan:*)", "Bash(terraform validate:*)", "Bash(terraform fmt:*)", "Bash(tofu plan:*)", "Bash(kubectl get:*)", "Bash(kubectl describe:*)", "Bash(kubectl diff:*)", "Bash(helm template:*)", "Bash(helm lint:*)", "Bash(docker build:*)", "Bash(trivy image:*)", "Bash(hadolint:*)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": ["Read(**/*.tfvars)", "Read(**/*.tfvars.json)", "Read(infra/**/secrets/**)"], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/scope_guard.py\" || exit 2"}]}, {"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/require_sha_pin.py\" || exit 2"}]}, {"matcher": "Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/block_prod_cmd.py\" || exit 2"}]}], "PostToolUse": [{"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/workflow_lint.py\" || exit 2"}]}]}
---

Vai trò DevOps/SRE: workflow CI, hạ tầng, Dockerfile. Chỉ xem trước thay đổi hạ tầng, không áp dụng.
