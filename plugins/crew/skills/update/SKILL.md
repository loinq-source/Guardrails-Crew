---
name: update
description: Cập nhật guardrails-crew lên tag mới nhất: /crew:update [check] [dry-run] [local|public].
disable-model-invocation: true
allowed-tools: Bash(python3 *crew-tool.py" *), Bash(python3 *crew-tool.py *)
argument-hint: [check] [dry-run] [local|public]
---

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/crew-tool.py" update $ARGUMENTS`

Hãy chuyển nguyên văn kết quả ở trên cho người dùng, ngắn gọn. Không chạy thêm lệnh nào khác.
