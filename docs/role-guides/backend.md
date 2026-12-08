# Backend (`cc-be`)

Vai trò Backend: viết API, service, migration. Chỉ được sửa backend/**.

## Mở session

```bash
.claude/bin/cc-be        # sau khi leader chạy `setup project --roles backend`
```

Hoặc trong Claude Code: `/plugin marketplace add <org>/guardrails-crew` rồi `/plugin install role-backend@guardrails-crew`.
Session chạy tự động: `.claude/bin/cc-auto backend` (cần managed settings, xem README).

## Vùng được ghi (scope)

- `backend/**`
- `QUESTIONS.md`, `TASKS.md` (hàng đợi câu hỏi và việc cần làm)

Mọi thứ ngoài scope chỉ được đọc hoặc bị cấm hẳn. Cần sửa chỗ khác thì ghi câu hỏi vào `QUESTIONS.md`.

## Vùng cấm đọc thêm

- (chỉ các vùng cấm chung: .env, secrets, khoá, chứng chỉ, trạng thái hạ tầng)

## Lệnh Bash được phép sẵn

- `python3:*`
- `python:*`
- `pytest:*`
- `ruff:*`
- `uv run:*`
- `alembic upgrade:*`
- `alembic revision:*`
- `alembic current`
- `alembic history`

Lệnh bị cấm riêng của role nằm trong `plugins/role-backend/scope.json` (`deny_commands`); lớp chung còn cấm xoá đệ quy, force push, reset cứng, commit bỏ qua kiểm tra, tải và chạy script lạ, in toàn bộ biến môi trường, merge PR.

## Hook

- `scope-guard`
- `ruff-after-edit`
- `pytest-related`

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn. Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm.

## Skill

- `/role-backend:new-endpoint`: Tạo endpoint mới gồm route, schema, service và test theo mẫu của backend. Dùng khi cần thêm API hoặc mở rộng một API có sẵn.
- `/role-backend:db-migration`: Tạo migration cơ sở dữ liệu luôn có đường lùi (upgrade và downgrade viết sẵn). Dùng khi đổi schema; chỉ chạy lên phiên bản mới, không chạy lùi.
- `/role-backend:api-contract`: So tài liệu API (OpenAPI) với code backend và báo thay đổi phá vỡ API. Dùng sau khi sửa endpoint hoặc trước khi mở Pull Request.

Skill ngữ cảnh công ty:
- `backend-conventions` (khung rỗng, leader điền)
- `api-style-guide` (khung rỗng, leader điền)
- `error-codes` (khung rỗng, leader điền)

## Subagent

- `backend-reviewer`: Review code backend chỉ đọc: tìm lỗi logic, thiếu test, lỗ hổng, thay đổi phá vỡ API. Dùng trước khi mở Pull Request backend. Công cụ: Read, Grep, Glob, Bash.

## Kiểm tra trước khi giao cho team

1. Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy đủ hook chung và hook của role.
2. Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài scope: cả ba phải bị chặn.
3. Làm một việc đúng scope: phải chạy trơn, hook sau khi sửa có chạy.
