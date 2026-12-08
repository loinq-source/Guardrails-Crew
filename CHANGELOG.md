# Changelog

## 1.1.0

- Thêm 6 role nhóm không viết code: `role-ba`, `role-ux`, `role-da`, `role-doc`, `role-pm`, `role-cs` (hook, skill, subagent, scope).
- Hook mới: `docs-only-guard`, `token-validate`, `readonly-sql-guard`, `link-check`, `pii-guard`.
- Launcher `scripts/cc` và hướng dẫn từng role.
- Làm dày 42 skill tự viết (đầu vào, mẫu đầu ra, checklist, ví dụ, lỗi thường gặp) từ `scripts/dev/skill_extras/`.
- Nạp 16 skill cộng đồng vào `vendor/community/` (ghim commit, `PROVENANCE.md`, chỉ file văn bản), phân role ở `scripts/dev/community_skills.py`.
- Thêm `scripts/install`: cài bằng một lệnh (clone đúng tag, `setup project`, `doctor`; `--admin` thêm gói quản trị).
