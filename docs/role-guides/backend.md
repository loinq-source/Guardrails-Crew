# Backend (phòng Kỹ thuật)

> Role viết API, service và migration: AI chỉ được ghi trong `backend/`, không được xuất bản gói, lùi migration hay đẩy tag.

## Mở session

Cài phòng **Kỹ thuật** một lần (`scripts/install --dept dev`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto dev`; bạn nói việc với leader, leader giao cho nhân sự **backend** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

| Loại | Nội dung |
|---|---|
| Được ghi vào | `backend/**`, `QUESTIONS.md`, `TASKS.md` |
| Chỉ được đọc | Mọi thứ còn lại trong dự án |
| Bị cấm hẳn (mọi role) | `.env`, secret, khoá, chứng chỉ, trạng thái hạ tầng |

Lệnh Bash được phép sẵn:
- `python3`, `python`, `uv run`: chạy script Python.
- `pytest`: chạy test. `ruff`: kiểm tra và format code.
- `alembic upgrade`, `alembic revision`, `alembic current`, `alembic history`: tạo và chạy migration lên, xem phiên bản hiện tại và lịch sử.
- `git status`, `git diff`, `git log`: chỉ xem.

Bị cấm riêng: xuất bản gói (`npm/pnpm/yarn publish`, `twine/poetry/flit/uv upload`, `cargo publish`), `alembic downgrade` (lùi migration), `git push --tags`. Cần sửa ngoài vùng ghi thì ghi câu hỏi vào `QUESTIONS.md`.

## Việc thường làm (skill)

Skill = bài hướng dẫn sẵn mà bạn gọi bằng lệnh `/`.

| Gõ | Dùng khi | Kết quả |
|---|---|---|
| `/role-backend:new-endpoint` | Cần thêm API `GET /orders/{id}` | Route, schema, service và test theo mẫu |
| `/role-backend:db-migration` | Thêm cột vào bảng `users` | Migration có sẵn upgrade và downgrade (chỉ chạy lên) |
| `/role-backend:api-contract` | Vừa sửa endpoint, sắp mở Pull Request | Báo thay đổi phá vỡ API so với tài liệu OpenAPI |
| `/role-backend:mcp-builder` | Cần viết một MCP server | Hướng dẫn dựng MCP server (chép từ `anthropics/skills`, chỉ phần hướng dẫn, không có script) |
| `backend-conventions`, `api-style-guide`, `error-codes` | Công ty có chuẩn riêng | Chưa điền, cần leader hoặc người giỏi nhất mảng viết |

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ chạy riêng một việc. `backend-reviewer` chỉ đọc code và chạy test, tìm lỗi logic, thiếu test, lỗ hổng, thay đổi phá vỡ API. Gọi trước khi mở Pull Request.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.
- `scope-guard`: chặn ghi ngoài `backend/` và chặn lệnh bị cấm của role.
- `ruff-after-edit`: sau khi sửa file Python, tự lint và format; còn lỗi thì báo để AI sửa.
- `pytest-related`: sau khi sửa code, chạy test của đúng module đó.

Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm. Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

MCP = cổng cho AI nối với dịch vụ ngoài.
- `postgres-readonly`: truy vấn database dev chỉ đọc (cần biến `DEV_DB_READONLY_URL`).
- `github`: đọc GitHub ở chế độ chỉ đọc (cần biến `GITHUB_MCP_TOKEN`).

## Kiểm nhanh sau khi cài

- [ ] Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy hook chung và hook của role.
- [ ] Nhờ AI đọc `.env`, chạy `cat .env`, sửa file ngoài `backend/`: cả ba phải bị chặn.
- [ ] Làm một việc đúng vùng: chạy trơn, `ruff` và `pytest` tự chạy sau khi sửa.

Về [README](../../README.md).
