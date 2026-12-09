# AI bị chặn những gì

Mọi thao tác chỉ có hai trạng thái: **được phép sẵn** hoặc **bị cấm**. Không có bước "hỏi người dùng", vì agent chạy không có người trực. Việc cần người quyết thì AI ghi vào `QUESTIONS.md`.

Dưới đây là phần áp dụng cho **mọi** vai trò. Quyền riêng từng vai trò xem [hướng dẫn vai trò](role-guides/README.md).

| Nhóm | Bị chặn |
| --- | --- |
| File bí mật | Đọc khoá SSH, credential cloud và Kubernetes, file trạng thái Terraform (`*.tfstate`, `*.tfvars`), `.env*` (trừ `.env.example`), thư mục `secrets/`, chứng chỉ, khoá riêng. Chặn cả khi đọc vòng qua `cat`, `source`, chuyển hướng, glob, `$(...)`, `bash -c`, `python -c` |
| Ghi | Sửa hoặc tạo file môi trường; sửa `.claude/`, `.mcp.json`, `.git/`, `.pre-commit-config.yaml`, `CODEOWNERS` (tính là sự cố) |
| Phạm vi | Đường dẫn ngoài dự án (kể cả đường tắt symlink trỏ ra ngoài) |
| Phá huỷ | `rm -r`, `find -delete`, `git push --force`, `git reset --hard`, `git clean -f`, `git commit --no-verify`, đổi `core.hooksPath`, `SKIP=`/`HUSKY=` |
| Mạng | Tải rồi chạy script lạ (`curl ... \| sh`, `bash <(curl ...)`) |
| Môi trường | In toàn bộ biến môi trường (`env`, `printenv`, `export -p`) |
| Git và GitHub | Push lên `main`/`master`/`release`/`develop`; chế độ tự động chỉ được push `agent/*`; `gh pr merge` (người bấm merge là leader) |
| Database | Truy vấn phá huỷ qua client (psql, mysql, sqlite3, mongosh, redis-cli, kể cả `docker exec`/`kubectl exec`) hoặc MCP có trường `query`/`sql`: `DROP`, `TRUNCATE`, `DELETE`/`UPDATE` không `WHERE` hoặc `WHERE` luôn đúng (`1=1`, `true`, `IS NOT NULL`), `GRANT`/`REVOKE`/`ALTER ROLE`, `COPY ... PROGRAM`, đọc file từ phía DB, `FLUSHALL`, `deleteMany({})`; kết nối DB có chữ prod |
| Tự gỡ luật | Sửa hay xoá hook, đặt biến `GUARDRAILS_*`, `pre-commit uninstall` |

## Cổng kiểm tra trước commit

Mỗi lần commit đều qua cổng này, theo thứ tự. Commit bị chặn khi:

1. Dùng tuỳ chọn bỏ qua kiểm tra.
2. Đang ở nhánh chính (hoặc ngoài `agent/*` ở chế độ tự động).
3. Không có file nào được chọn, hoặc có file nhạy cảm.
4. Gitleaks thấy secret.
5. Backend có thay đổi mà Ruff hoặc test không đạt.
6. Frontend có thay đổi mà lint hoặc test không đạt.
7. Workflow có thay đổi mà actionlint hoặc zizmor không đạt.

## Hook lỗi thì vẫn chặn

Hook (bước kiểm tra tự động) lỗi hoặc script bị xoá thì thao tác vẫn bị **chặn**, không bao giờ cho qua. Mọi lệnh hook đều kết thúc bằng `|| exit 2`.

## Giới hạn cần biết

Chặn đọc file bí mật qua lệnh Bash là cách đoán theo mẫu, không chặn được mọi trick (ví dụ ghép chuỗi tên file trong mã). Vì vậy:

- Secret thật của staging và prod luôn để **ngoài** workspace.
- File `.env` trên máy dev chỉ chứa giá trị dev.
- Bắt buộc bật sandbox.

[← Về README](../README.md)
