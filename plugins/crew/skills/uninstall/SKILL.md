---
name: uninstall
description: Gỡ guardrails-crew khỏi dự án: /crew:uninstall [dry-run].
disable-model-invocation: true
allowed-tools: Bash(python3 *crew-tool.py" *), Bash(python3 *crew-tool.py *)
argument-hint: [dry-run]
---

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/crew-tool.py" uninstall $ARGUMENTS`

Hãy chuyển nguyên văn kết quả ở trên cho người dùng, ngắn gọn. Không chạy thêm lệnh nào khác.
