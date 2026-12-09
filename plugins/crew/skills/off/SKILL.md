---
name: off
description: Tắt mọi vai trò guardrails-crew cho dự án này (giữ lớp chung).
disable-model-invocation: true
allowed-tools: Bash(python3 *crew-tool.py" *), Bash(python3 *crew-tool.py *)
---

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/crew-tool.py" role off`

Hãy chuyển nguyên văn kết quả ở trên cho người dùng, ngắn gọn. Không chạy thêm lệnh nào khác.
