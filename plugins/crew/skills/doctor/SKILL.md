---
name: doctor
description: Kiểm tra sức khoẻ cài đặt guardrails-crew (cần đã cài qua /crew:install).
disable-model-invocation: true
allowed-tools: Bash(python3 *crew-tool.py" *), Bash(python3 *crew-tool.py *)
---

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/crew-tool.py" doctor`

Hãy chuyển nguyên văn kết quả ở trên cho người dùng, ngắn gọn. Không chạy thêm lệnh nào khác.
