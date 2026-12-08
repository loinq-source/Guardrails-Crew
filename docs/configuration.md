# Cấu hình

## `.claude/crew.json`

File trong dự án, sửa qua Pull Request:

```json
{
  "layout": { "backend": "backend", "frontend": "frontend", "mobile": "mobile" },
  "protected_branches": ["main", "master", "release", "develop"],
  "max_consecutive_blocks": 5,
  "verify": { "backend_test": [["python3", "-m", "pytest", "-q", "backend"]] }
}
```

| Khoá | Ý nghĩa |
| --- | --- |
| `layout` | Tên thư mục backend, frontend, mobile nếu khác mặc định |
| `protected_branches` | Nhánh cấm commit và push |
| `max_consecutive_blocks` | Bị chặn liên tiếp bao nhiêu lần thì agent dừng hẳn (chỉ chế độ tự động) |
| `verify` | Ghi đè lệnh kiểm tra của cổng commit (`backend_lint`, `backend_test`, `frontend_lint`, `frontend_test`, `workflow_lint`); `{backend}` và `{frontend}` được thay bằng tên thư mục |

Vai trò Data analyst còn dùng `max_rows` (số dòng tối đa của một câu SQL, mặc định 1000) và `da_deny_tables` (danh sách bảng không được truy vấn).

## Biến môi trường

| Biến | Tác dụng |
| --- | --- |
| `GUARDRAILS_AUTO=1` | Bật chế độ tự động (`cc-auto` tự đặt, agent không đổi được) |
| `GUARDRAILS_MAX_BLOCKS` | Ghi đè ngưỡng bị chặn liên tiếp |
| `GUARDRAILS_MAX_ROWS` | Ghi đè số dòng tối đa của SQL (Data analyst) |
| `GUARDRAILS_NOTIFY_WEBHOOK` | URL Slack incoming webhook (https) |
| `GUARDRAILS_MANAGED_DIR` | Thư mục gói quản trị nếu không dùng đường dẫn mặc định |
| `GUARDRAILS_EXTRA_ALLOWED` | Thư mục ngoài dự án được phép đọc (cách nhau bằng `:`) |
| `GUARDRAILS_CMD_<CÔNG-CỤ>` | Ghi đè lệnh một công cụ (`RUFF`, `PYTEST`, `GITLEAKS`, `ACTIONLINT`...) khi công cụ nằm chỗ đặc biệt |
| `CLAUDE_BIN` | Đường dẫn tới `claude` nếu không có trong `PATH` |
| `GITHUB_MCP_TOKEN`, `DEV_DB_READONLY_URL` | Token GitHub (chỉ đọc) và URL database dev chỉ đọc cho các MCP của vai trò. Để trong môi trường của máy hoặc bot, **không** để vào repo |

## Skill ngữ cảnh công ty

Các skill như `backend-conventions`, `api-style-guide`, `error-codes`, `company-design-system`, `deploy-process`, `security-policy`, `schema-guide`... hiện còn **trống**. Người giỏi nhất mỗi mảng điền nội dung qua Pull Request. Chưa điền thì AI nói rõ "chưa có chuẩn" thay vì tự bịa.

## Skill cộng đồng

Một số skill mở (của Anthropic, Vercel, Trail of Bits) đã được chép vào `vendor/community/`, khoá theo commit, kèm file `PROVENANCE.md` ghi nguồn. Chỉ chép phần hướng dẫn (file văn bản), không chép script. Chi tiết trong [development.md](development.md).

[← Về README](../README.md)
