# Sửa lỗi thường gặp

| Triệu chứng | Nguyên nhân và cách xử lý |
| --- | --- |
| Mọi commit bị chặn, báo "chưa cài gitleaks" (hoặc ruff, actionlint...) | Công cụ bắt buộc chưa có trong `PATH` của user chạy agent. Cài rồi chạy lại `setup doctor` |
| `cc-auto` không chịu chạy | `doctor` không đạt, thường do thiếu gói quản trị hoặc lệch dấu vân tay. Chạy `scripts/setup doctor --require-managed` và xem các dòng `FAIL` |
| Agent báo "đã bị dừng (halt)" | Bị chặn liên tiếp quá ngưỡng, có sự cố, hoặc lệch dấu vân tay. Đọc `.claude/crew-state/halt` và `audit.jsonl` để biết lý do. Xử lý xong thì xoá `halt` và `blocks.json` trong `.claude/crew-state/` rồi mở lại session |
| Báo lệch dấu vân tay bộ hook | File hook bị sửa hoặc xoá. Chạy lại `setup project ...` (hoặc `install-managed` cho gói quản trị) từ bản clone đúng tag, và tìm hiểu vì sao nó bị đổi |
| `doctor` báo FAIL "không có quy tắc phải hỏi" | Dự án có sẵn `permissions.ask` trong `.claude/settings.json` (Crew không tự thêm, `setup` in cảnh báo và giữ nguyên). Kế hoạch cấm quy tắc `ask` vì agent tự động hoặc người bấm nhanh có thể duyệt nhầm. Chuyển lệnh nguy hiểm sang `permissions.deny`, xoá phần còn lại (hook đã chặn push lên `main`), rồi chạy lại `doctor` |
| `scripts/install` báo "không đứng đúng một tag" | Bản clone không phải bản phát hành. Clone lại bằng `git clone -b <tag> --depth 1 <URL>` |
| AI bị chặn khi cần đọc `.env` | Đúng thiết kế. AI ghi câu hỏi vào `QUESTIONS.md`; leader đưa giá trị giả hoặc tự làm phần đó |
| Muốn thêm quyền cho một vai trò | Sửa `scripts/dev/roles_data.py` (hoặc `roles_data_nocode.py`), chạy `python3 scripts/dev/build-roles.py`, mở Pull Request cho leader duyệt. Không sửa tay file được sinh ra |

Lưu ý: tên một số khoá cấu hình của Claude Code (sandbox, `ConfigChange`, `--worktree`, `--permission-mode auto`, `updatedMCPToolOutput`) có thể khác giữa các phiên bản. Hãy thử trên một máy agent thật trước khi triển khai rộng. Các điểm còn chờ leader quyết ở [QUESTIONS-FOR-LEADER.md](QUESTIONS-FOR-LEADER.md).

[← Về README](../README.md)
