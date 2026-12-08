# Những gì bị chặn

Quy tắc của lớp chung áp dụng cho mọi role. Quyền riêng từng role xem [hướng dẫn từng role](role-guides/README.md).

Lớp chung, áp dụng cho mọi role:

| Nhóm | Bị chặn |
| --- | --- |
| File nhạy cảm | Đọc khoá SSH, credential cloud, Kubernetes, file trạng thái Terraform (`*.tfstate`, `*.tfvars`), `.env*` (trừ `.env.example`), thư mục `secrets/`, chứng chỉ và khoá riêng. Chặn cả khi đọc qua `cat`, `source`, chuyển hướng, glob, `$(...)`, `bash -c`, `python -c` |
| Ghi | Sửa hoặc tạo file môi trường; sửa `.claude/`, `.mcp.json`, `.git/`, `.pre-commit-config.yaml`, `CODEOWNERS` (tính là sự cố) |
| Phạm vi | Đường dẫn ngoài project (kể cả symlink thoát ra ngoài) |
| Phá huỷ | `rm -r`, `find -delete`, `git push --force`, `git reset --hard`, `git clean -f`, `git commit --no-verify` (kể cả `-n`, `-nm`), đổi `core.hooksPath`, `SKIP=`/`HUSKY=` |
| Mạng | Tải và chạy script lạ (`curl ... \| sh`, `bash <(curl ...)`) |
| Môi trường | In toàn bộ biến môi trường (`env`, `printenv`, `export -p`, `os.environ`) |
| Git và GitHub | Push lên main/master/release/develop; chế độ tự động chỉ push `agent/*`; `gh pr merge` (người bấm merge là leader) |
| Tự gỡ luật | Sửa hay xoá hook, đặt `GUARDRAILS_*`, `pre-commit uninstall` |

Cổng `verify-before-commit`, theo thứ tự, chặn khi: dùng tuỳ chọn bỏ qua kiểm tra; đang ở nhánh chính (hoặc ngoài `agent/*` ở chế độ tự động); không có file nào được chọn hoặc có file nhạy cảm; Gitleaks thấy secret; backend có thay đổi mà Ruff hoặc test không đạt; frontend có thay đổi mà lint hoặc test không đạt; workflow có thay đổi mà actionlint hoặc zizmor không đạt.

Hook lỗi hoặc script bị xoá thì thao tác vẫn bị chặn: mọi lệnh hook đều kết thúc bằng `|| exit 2`. Bảng quyền riêng của từng role (vùng ghi, vùng cấm đọc, lệnh được phép) nằm ở [hướng dẫn từng role](role-guides/README.md) và `plugins/role-<role>/scope.json`.

Giới hạn cần biết: chặn đọc file nhạy cảm qua Bash là heuristic, không chặn được mọi cách (ví dụ ghép chuỗi tên file trong mã). Vì vậy secret thật của staging và prod luôn để ngoài workspace, `.env` trên máy dev chỉ chứa giá trị dev, và sandbox bắt buộc.

[← Về README](../README.md)
