---
name: verify
description: Chạy đúng bộ kiểm tra như CI (Gitleaks, Ruff, actionlint, zizmor, Semgrep, cùng test và lint của backend/frontend nếu có thay đổi). Dùng khi người dùng gọi /verify, trước khi commit, và sau khi sửa xong một việc trong TASKS.md; còn lỗi thì sửa rồi chạy lại cho tới khi đạt.
allowed-tools: Bash(python3:*), Read, Grep, Glob
---

# /verify

1. Chạy `python3 "${CLAUDE_PLUGIN_ROOT}/skills/verify/scripts/verify.py"` (thêm `--all` nếu muốn quét toàn repo).
2. Script chỉ xét file đã đổi: quét secret (Gitleaks bắt buộc, kèm bộ quét tích hợp), Ruff + pytest cho `backend/`, lint + test cho `frontend/`, actionlint + zizmor cho workflow, Semgrep nếu repo có `.semgrep.yml`.
3. Còn lỗi thì sửa đúng chỗ báo, không tắt hay nới luật, rồi chạy lại.
4. Chỉ commit khi script báo ĐẠT. Hook `verify-before-commit` sẽ chạy lại toàn bộ bước này; commit không qua được cổng là bị chặn.
5. Công cụ chưa cài (ruff, gitleaks, actionlint...) được báo là lỗi, không tự bỏ qua. Ghi vào QUESTIONS.md để leader cài, đừng tự cài từ internet.
