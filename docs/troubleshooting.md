# Xử lý sự cố

Triệu chứng thường gặp và cách xử lý.

| Triệu chứng | Nguyên nhân và cách xử lý |
| --- | --- |
| Mọi commit bị chặn, thông báo "chưa cài gitleaks" (hoặc ruff, actionlint...) | Công cụ bắt buộc chưa có trong `PATH` của user chạy agent. Cài rồi chạy lại `doctor` |
| `cc-auto` từ chối chạy | `doctor` không đạt (thường thiếu managed hoặc lệch dấu vân tay). Chạy `setup doctor --require-managed` xem mục `FAIL` |
| Agent báo "đã bị dừng (halt)" | Bị chặn liên tiếp quá ngưỡng, có sự cố, hoặc lệch dấu vân tay. Đọc `.claude/crew-state/halt` và `audit.jsonl` để biết lý do. Xử lý xong thì xoá `halt` và `blocks.json` trong `.claude/crew-state/` rồi mở lại session |
| Lệch dấu vân tay bộ hook | File hook bị sửa hoặc xoá. Chạy lại `setup project ...` (hoặc `install-managed` cho managed) từ clone đúng tag, kiểm tra vì sao nó bị đổi |
| Agent bị chặn khi cần đọc `.env` | Đúng thiết kế. Agent ghi câu hỏi vào `QUESTIONS.md`; leader cung cấp giá trị giả hoặc tự làm phần đó |
| Muốn thêm quyền cho một role | Sửa `scripts/dev/roles_data.py` (hoặc `roles_data_nocode.py`), chạy `build-roles.py`, mở Pull Request cho leader duyệt. Không sửa tay file sinh ra |

Lưu ý: tên một số khoá cấu hình Claude Code (sandbox, `ConfigChange`, `--worktree`, `--permission-mode auto`, `updatedMCPToolOutput`) tuỳ phiên bản. Chạy thử trên một máy agent thật trước khi triển khai rộng; các điểm còn chờ leader quyết nằm ở [QUESTIONS-FOR-LEADER.md](QUESTIONS-FOR-LEADER.md).

[← Về README](../README.md)
