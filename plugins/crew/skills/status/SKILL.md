---
name: status
description: Xem guardrails-crew đã cài chưa, phiên bản nào, vai trò nào đang bật.
disable-model-invocation: true
allowed-tools: Bash(python3 *crew-tool.py" *), Bash(python3 *crew-tool.py *)
---

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/crew-tool.py" status`

Hãy chuyển nguyên văn kết quả ở trên cho người dùng, ngắn gọn. Không chạy thêm lệnh nào khác.
