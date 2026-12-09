---
name: doc
description: Bật vai trò doc (cc-doc) cho dự án này và tắt các vai trò khác.
disable-model-invocation: true
allowed-tools: Bash(python3 *crew-tool.py" *), Bash(python3 *crew-tool.py *)
---

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/crew-tool.py" role doc`

Hãy chuyển nguyên văn kết quả ở trên cho người dùng, ngắn gọn. Không chạy thêm lệnh nào khác.
