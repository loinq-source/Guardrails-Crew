# Dùng trong ứng dụng (VS Code, Claude desktop)

Ứng dụng không có terminal để gõ `cc-auto`. Thay vào đó có plugin **`crew`** với các lệnh bắt đầu bằng `/crew:`.

> Phần này **chưa được thử trong ứng dụng thật**; đã có test cho phần script. Làm theo [danh sách thử tay](#thử-tay-lần-đầu) bên dưới trước khi dùng cho cả team.

## Cài một lần

**Cách nhanh:** chạy lệnh cài (`scripts/install` hoặc `scripts/update`) trên máy. Nó tự đăng ký danh mục `guardrails-crew` từ bản đã tải về `~/.gc` và cài plugin `crew` (chỉ các lệnh, không bật hook vai trò cho mọi dự án). Trên terminal nó hỏi `[Y/n]` (Enter là đồng ý; `--no-app` để bỏ qua). Sau đó mở session mới trong ứng dụng là thấy `/crew:...`. Cần có lệnh `claude` trong `PATH`; nếu không có, lệnh cài in sẵn hai lệnh để chạy tay.

**Cách thủ công** (khi cài không qua terminal):

Trong khung chat của ứng dụng:

1. `/plugin marketplace add loinq-source/Guardrails-Crew` (tên danh mục là `guardrails-crew`).
2. Cài plugin `crew` (các lệnh) bằng giao diện `/plugin`, rồi cài phòng ban bằng `/crew:install <mã-phòng>` (có sẵn mọi vai trò của phòng).

## Các lệnh

Chỉ **người dùng gõ** mới chạy được; AI không tự gọi các lệnh này.

| Gõ | Làm gì |
| --- | --- |
| `/crew:status` | Xem đã cài chưa, phiên bản nào, phòng ban nào |
| `/crew:install dev` | Cài **một phòng ban** vào dự án, có sẵn mọi vai trò của phòng (mã: `dev`, `product`, `data`, `support`). Như lệnh terminal: tải đúng bản tag về `~/.gc` rồi cài. Thêm `dry-run` để xem trước |
| `/crew:uninstall` | Gỡ khỏi dự án (thêm `dry-run` để xem trước). Cần có `~/.gc` (có sau khi chạy `/crew:install`) |
| `/crew:auto` (thêm `--all` hoặc một mã phòng) | Kiểm tra điều kiện, liệt kê phòng ban đã cài chạy agent tự động (đã cài local, có việc trong `TASKS.md`, có gói quản trị, có tmux nếu mở nhiều session) rồi **in** lệnh `cc-auto ...` để bạn chạy trong terminal. Ứng dụng không mở được phiên Claude Code mới, nên lệnh này không tự khởi động agent |
| `/crew:update` | Cập nhật lên tag mới nhất (thêm `check` để chỉ xem, `dry-run` để xem trước) |
| `/crew:doctor` | Kiểm tra sức khoẻ cài đặt (cần có `~/.gc`) |

Không còn lệnh bật từng vai trò (`/crew:be`...): cài phòng ban nào là có sẵn mọi vai trò của phòng đó, và leader giao việc cho họ trong session mở bằng `cc-auto <mã-phòng>`.

## Khác với terminal ở đâu

| | Terminal | Ứng dụng |
| --- | --- | --- |
| Cài một phòng ban | `scripts/install --dept dev` | `/crew:install dev` |
| Mở session leader của phòng (`cc-auto`) | Có | Không tự mở được; `/crew:auto` in lệnh để chạy trong terminal, hoặc `cc-auto <mã-phòng> --app` mở sẵn một cuộc trò chuyện trong ứng dụng |

Mức bảo vệ cao nhất vẫn là gói quản trị (`--admin`) vì áp dụng cho mọi session, kể cả ứng dụng.

## Thử tay lần đầu

Chưa kiểm được trong ứng dụng, cần ai đó thử và ghi lại kết quả:

- [ ] `/crew:status` hiện ra và chạy được (lệnh `!` chạy script).
- [ ] Gõ `/crew:` thấy đủ lệnh; AI không tự gọi được chúng.
- [ ] Nhờ AI đọc `.env` và sửa file ngoài vùng của vai trò: bị chặn.
- [ ] `/crew:install dev dry-run` chạy được (cần mạng và `git`).

Nếu một mục không đạt, ghi lại và báo để chỉnh. 

[← Về README](../README.md)
