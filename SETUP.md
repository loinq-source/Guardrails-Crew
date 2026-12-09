# Cài đặt

## Cần có
- macOS hoặc Linux, `python3` 3.10 trở lên, `git`, Claude Code (lệnh `claude`).

## Cài một lần
```bash
./run-team.sh --no-launch    # chép ứng dụng vào ~/.local/share/crewhub và tạo lệnh ~/.local/bin/crewhub
```
Muốn cài rồi mở luôn: `./run-team.sh` (hỏi thư mục dự án và phòng ban). Hoặc bấm đúp `install.command`.

## Chạy
```bash
cd <dự án git đã có commit>
crewhub dev                  # phòng ban: dev, product, data, support
crewhub dev --restart        # dựng lại đội mới (lời nhắc, vai trò mới)
crewhub check                # xem còn thiếu gì trước khi chạy
```
Trang điều khiển mở ở http://localhost:8787 (tự chọn cổng trống nếu bận). Bộ nhớ đội lưu ở `<dự án>/.crewhub/memory/team-memory.md`.

## Chỉnh vai trò
Sửa hoặc thêm `.claude/agents/<vai>.md`, thêm phòng ban trong `monitor/departments.json`, rồi cài lại. Chạy thử: `python3 -m unittest discover -s tests`.
