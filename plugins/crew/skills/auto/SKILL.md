---
name: auto
description: Kiểm tra điều kiện chạy agent tự động và in lệnh cc-auto cần chạy trong terminal: /crew:auto [--all|mã-phòng|vai-trò].
disable-model-invocation: true
allowed-tools: Bash(python3 *crew-tool.py" *), Bash(python3 *crew-tool.py *)
argument-hint: [--all|mã-phòng|vai-trò]
---

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/crew-tool.py" auto $ARGUMENTS`

Hãy chuyển nguyên văn kết quả ở trên cho người dùng, ngắn gọn. Không chạy thêm lệnh nào khác.
