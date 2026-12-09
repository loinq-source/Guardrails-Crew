---
name: install
description: Cài guardrails-crew: /crew:install <vai-trò,...> [local|public] [dry-run].
disable-model-invocation: true
allowed-tools: Bash(python3 *crew-tool.py" *), Bash(python3 *crew-tool.py *)
argument-hint: <vai-trò,...> [local|public] [dry-run]
---

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/crew-tool.py" install $ARGUMENTS`

Hãy chuyển nguyên văn kết quả ở trên cho người dùng, ngắn gọn. Không chạy thêm lệnh nào khác.
