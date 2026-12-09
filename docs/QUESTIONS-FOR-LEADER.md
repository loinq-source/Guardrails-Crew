# Việc đang chờ leader quyết

Kế hoạch gốc chưa nói rõ một số điểm. Bộ công cụ đã chọn phương án **an toàn hơn** cho từng điểm. Trang này có hai phần: việc cần bạn cung cấp thông tin, và các lựa chọn đã áp dụng sẵn (chỉ cần đổi nếu không đồng ý, bằng Pull Request).

## Phần 1. Cần bạn cung cấp hoặc quyết

| # | Việc | Vì sao cần | Bạn làm gì |
| --- | --- | --- | --- |
| 1 | **Tên MCP server thật** cho Jira/Linear/Confluence/Notion (BA, PM), kho dữ liệu (Data analyst), helpdesk (Support) | Chưa biết công ty dùng hệ thống nào nên chưa cấu hình. Các vai trò này hiện chưa kết nối được. Trợ lý phụ đã đặt tạm tên `mcp__jira`, `mcp__linear`, `mcp__warehouse`, `mcp__helpdesk` | Chọn hệ thống, cấp tài khoản **chỉ đọc**, đưa tên server và địa chỉ |
| 2 | **Tên thư mục và bảng chứa dữ liệu cá nhân (PII)** | Cấm Support và Data analyst đọc dữ liệu khách hàng thô. Hiện đoán theo quy ước (`data/raw/**`, `**/pii/**`, bảng có chữ `pii`) | Đưa tên thật; chỉnh `da_deny_tables` trong `.claude/crew.json` và `deny_read` trong `scope.json` |
| 3 | **Chốt quy ước đặt tên plugin** | Kế hoạch ví dụ `role-backend`; 6 vai trò không code đặt theo tên lệnh (`role-ba`, `role-ux`...) | Chọn một quy ước chung cho cả 14 vai trò |
| 4 | **Người review skill cộng đồng** | 16 skill đã chép vào `vendor/community/` nhưng chưa ai đọc kỹ từng cái. Trail of Bits dùng giấy phép CC-BY-SA-4.0 (ShareAlike) | Giao người review; nhờ pháp chế xem giấy phép; quyết có giữ `docx` không |
| 5 | **`next-best-practices`** | Có trong kế hoạch nhưng **không nạp được**: kho gốc `vercel-labs/next-skills` đã chuyển sang `vercel/next.js`, kiến thức nay đi kèm tài liệu Next.js chứ không còn là skill | Chọn dùng skill workflow của `vercel/next.js` hoặc bỏ mục này |
| 6 | **Skill ngữ cảnh công ty** (quy ước backend, API, mã lỗi, design system, quy trình deploy, chính sách bảo mật, định nghĩa metric, schema, style guide tài liệu...) | Hiện là khung rỗng, AI sẽ nói rõ "chưa có chuẩn" thay vì bịa | Giao người giỏi nhất mỗi mảng viết và review |
| 7 | **Kiểm tay trên Claude Code thật** | `pii-guard` thay kết quả MCP bằng bản đã che qua `updatedMCPToolOutput`; một số khoá cấu hình (`sandbox.failIfUnavailable`, `ConfigChange`, `--worktree`, `--permission-mode auto`) tuỳ phiên bản. Không kiểm tự động được | Thử trên một máy agent thật trước khi triển khai rộng |
| 8 | **Cài công cụ trên máy chạy agent** | Thiếu gitleaks thì mọi commit bị chặn | Cài gitleaks, ruff, actionlint, zizmor trên máy hoặc image agent |
| 9 | **Trần chi phí** | Hook không thấy số liệu chi phí nên chưa làm | Nếu cần, đặt trần ở phía gói hoặc API |
| 10 | **Skill cộng đồng và MCP còn thiếu** | Chưa có | Đưa danh sách bổ sung nếu muốn |

## Phần 2. Lựa chọn đã áp dụng sẵn

Bạn không cần làm gì, trừ khi muốn đổi.

### Quyền ghi và file được bảo vệ

| Chủ đề | Đang áp dụng | Muốn đổi thì |
| --- | --- | --- |
| Hook "hỏi trước khi sửa file được bảo vệ" | Không hỏi. Sửa `.claude/`, `.mcp.json`, `.git/`, `.pre-commit-config.yaml`, `CODEOWNERS` bị từ chối và tính là sự cố (agent tự động dừng, báo leader) | Leader tự sửa các file này qua Pull Request |
| `.env.example` | Chỉ được đọc; mọi `.env*` đều cấm ghi | Leader hoặc người được giao cập nhật |
| QA ghi file test ở đâu | `tests/**`, `e2e/**`, `**/*.test.*`, `**/*.spec.*`, `**/test_*.py`, `**/*_test.py`, `**/__tests__/**`, `**/conftest.py` | Sửa `plugins/role-qa/scope.json` (qua dữ liệu vai trò) |
| Hook chặn ghi ngoài vùng | Thêm cho mọi vai trò (kế hoạch chỉ ghi tên ở vài vai trò) để "ngoài vùng bị cấm" được thực thi thật. Chỉ siết thêm, không mở thêm quyền | |
| `QUESTIONS.md` và `TASKS.md` | Mọi vai trò đều được ghi, để AI có cách báo câu hỏi cho leader | |
| Tech writer và changelog | Tech writer ghi `docs/**` (changelog hướng người dùng ở `docs/changelog.md`); `CHANGELOG.md` gốc thuộc tech lead | |

### Git và chế độ tự động

| Chủ đề | Đang áp dụng | Muốn đổi thì |
| --- | --- | --- |
| Push ở chế độ tương tác | Chỉ cấm push lên nhánh bảo vệ và cấm force. Chỉ ép nhánh `agent/*` khi chạy `cc-auto` | Đổi `_push_problem` trong thư viện hook |
| Nhánh bảo vệ | `main`, `master`, `release*`, `develop` | Sửa `protected_branches` trong `.claude/crew.json` |
| Ngưỡng bị chặn liên tiếp thì dừng | 5 lần (chỉ chế độ tự động); một lần cho qua là đặt lại bộ đếm. Commit bị cổng chặn cũng tính vào | `max_consecutive_blocks` hoặc `GUARDRAILS_MAX_BLOCKS` |
| Gitleaks ở cổng commit | Bắt buộc, không có đường thay thế. Bộ quét tích hợp chạy thêm | |
| `setup project --open-pr` | Chỉ chạy khi có cờ; cần tài khoản `gh` có quyền. Mặc định chỉ in thay đổi | |

### Giới hạn kỹ thuật

| Chủ đề | Đang áp dụng | Ghi chú |
| --- | --- | --- |
| Chặn đọc file bí mật qua Bash | Chặn các cách phổ biến (`cat`, `source`, chuyển hướng, glob, `$(...)`, `bash -c`, `python -c`). Không chặn được mọi trick | Lớp thật sự: secret staging/prod để ngoài workspace, `.env` dev chỉ chứa giá trị dev, bắt buộc sandbox |
| Chặn SQL phá huỷ (`sql-guard`, hook chung cho mọi vai trò) | Chỉ xét lệnh qua client DB (psql, mysql, sqlite3, duckdb, bq, mongosh, redis-cli...) và MCP có trường `query`/`sql`. Không thấy SQL chạy qua ORM hay script, và không biết `WHERE` rộng kiểu `id >= 0`. Không chặn migration (`alembic upgrade`) | Quyền database thật phải là tài khoản chỉ đọc ở phía server |
| Data analyst chạy SQL | Một câu lệnh, chỉ đọc, bắt buộc `LIMIT` ở cuối (kể cả `count(*)`), trần 1000 dòng | `max_rows` hoặc `GUARDRAILS_MAX_ROWS` |
| `pii-guard` | Chạy sau khi công cụ đã trả kết quả nên không gỡ được dữ liệu khỏi ngữ cảnh. MCP: thay bằng bản đã che. Lớp chính vẫn là cấm đọc dữ liệu thô | Xem việc 7 ở Phần 1 |
| `link-check` của Tech writer | Chỉ kiểm link nội bộ; link `http(s)` bỏ qua vì AI không có mạng ra ngoài | Cần kiểm link ngoài thì làm ở CI |
| Lệnh Bash của UX, Data analyst, Tech writer, PM | Chỉ lệnh xem lịch sử git; SQL đi qua MCP kho dữ liệu | Thêm lệnh nếu cần (ví dụ build tài liệu) |
| `settings.json` trong plugin | Quyền ghi thực thi bằng hook và `scope.json`; `settings.json` nạp qua `--settings` | |

### MCP đã cấu hình

- **8 vai trò có code:** GitHub (chỉ đọc), PostgreSQL chỉ đọc, Playwright, Figma, Context7. Không có secret; token lấy từ biến môi trường `GITHUB_MCP_TOKEN` và `DEV_DB_READONLY_URL`; khoá phiên bản.
- **UX:** Figma, Playwright. **Tech writer:** GitHub chỉ đọc.

[← Về README](../README.md)
