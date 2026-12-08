# Cấu hình

`.claude/crew.json`, biến môi trường và skill ngữ cảnh công ty.

**`.claude/crew.json`** (trong dự án, sửa qua Pull Request):

```json
{
  "layout": { "backend": "backend", "frontend": "frontend", "mobile": "mobile" },
  "protected_branches": ["main", "master", "release", "develop"],
  "max_consecutive_blocks": 5,
  "verify": { "backend_test": [["python3", "-m", "pytest", "-q", "backend"]] }
}
```

- `layout`: tên thư mục backend, frontend, mobile nếu khác mặc định.
- `protected_branches`: nhánh cấm commit và push.
- `max_consecutive_blocks`: ngưỡng bị chặn liên tiếp thì agent dừng hẳn (chỉ chế độ tự động).
- `verify`: ghi đè lệnh kiểm tra của cổng (`backend_lint`, `backend_test`, `frontend_lint`, `frontend_test`, `workflow_lint`); `{backend}` và `{frontend}` được thay bằng tên thư mục.

**Biến môi trường:**

| Biến | Tác dụng |
| --- | --- |
| `GUARDRAILS_AUTO=1` | Chế độ tự động (`cc-auto` tự đặt; agent không đổi được) |
| `GUARDRAILS_MAX_BLOCKS` | Ghi đè ngưỡng bị chặn liên tiếp |
| `GUARDRAILS_NOTIFY_WEBHOOK` | URL Slack incoming webhook (https) |
| `GUARDRAILS_MANAGED_DIR` | Thư mục managed nếu không dùng đường dẫn mặc định |
| `GUARDRAILS_EXTRA_ALLOWED` | Thư mục ngoài project được phép đọc (cách nhau bằng `:`) |
| `GUARDRAILS_CMD_<CÔNG-CỤ>` | Ghi đè lệnh công cụ (`RUFF`, `PYTEST`, `GITLEAKS`, `ACTIONLINT`...), dùng khi công cụ nằm chỗ đặc biệt |
| `CLAUDE_BIN` | Đường dẫn tới `claude` nếu không có trong `PATH` |
| `GITHUB_MCP_TOKEN`, `DEV_DB_READONLY_URL` | Token GitHub (chỉ đọc) và URL DB dev chỉ đọc cho MCP của role; để trong môi trường của máy/bot, không để vào repo |

**Skill ngữ cảnh công ty** (`backend-conventions`, `api-style-guide`, `error-codes`, `company-design-system`, `deploy-process`, `security-policy`, `schema-guide`...) hiện là khung rỗng trong `plugins/role-*/skills/`. Người giỏi nhất mỗi mảng điền nội dung qua Pull Request; chưa điền thì Claude nói rõ là chưa có chuẩn thay vì tự bịa.

[← Về README](../README.md)
