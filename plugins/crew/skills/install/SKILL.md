---
name: install
description: Cài MỘT phòng ban vào dự án, có sẵn mọi vai trò: /crew:install <mã-phòng> [dry-run].
disable-model-invocation: true
allowed-tools: Bash(python3 *crew-tool.py" *), Bash(python3 *crew-tool.py *)
argument-hint: <mã-phòng> [dry-run]
---

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/crew-tool.py" install $ARGUMENTS`

Hãy chuyển nguyên văn kết quả ở trên cho người dùng, ngắn gọn. Không chạy thêm lệnh nào khác.
