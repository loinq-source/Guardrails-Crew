# Dùng trong ứng dụng (VS Code, Claude desktop)

Ứng dụng không có terminal để gõ `cc-be`. Thay vào đó có plugin **`crew`** với các lệnh bắt đầu bằng `/crew:`.

> Phần này **chưa được thử trong ứng dụng thật**; đã có test cho phần script. Làm theo [danh sách thử tay](#thử-tay-lần-đầu) bên dưới trước khi dùng cho cả team.

## Cài một lần

**Cách nhanh:** chạy lệnh cài (`scripts/install` hoặc `scripts/update`) trên máy. Nó tự đăng ký danh mục `guardrails-crew` từ bản đã tải về `~/.gc` và cài plugin `crew` (chỉ các lệnh, không bật hook vai trò cho mọi dự án). Trên terminal nó hỏi `[Y/n]` (Enter là đồng ý; `--no-app` để bỏ qua). Sau đó mở session mới trong ứng dụng là thấy `/crew:...`. Cần có lệnh `claude` trong `PATH`; nếu không có, lệnh cài in sẵn hai lệnh để chạy tay.

**Cách thủ công** (khi cài không qua terminal):

Trong khung chat của ứng dụng:

1. `/plugin marketplace add loinq-source/Guardrails-Crew` (tên danh mục là `guardrails-crew`).
2. Cài các plugin: `crew` (các lệnh), `common` (lớp bảo vệ chung) và plugin vai trò bạn cần (ví dụ `role-backend`). Có thể cài bằng giao diện `/plugin` hoặc để lệnh `/crew:...` bên dưới bật giúp.

## Các lệnh

Chỉ **người dùng gõ** mới chạy được; AI không tự gọi các lệnh này.

| Gõ | Làm gì |
| --- | --- |
| `/crew:status` | Xem đã cài chưa, phiên bản nào, vai trò nào đang bật |
| `/crew:be` (hoặc `fe`, `mb`, `qa`, `ops`, `sec`, `db`, `lead`, `ba`, `ux`, `da`, `doc`, `pm`, `cs`) | Bật vai trò đó cho **dự án này** và tắt các vai trò khác (ghi `.claude/settings.local.json`, không đụng file dùng chung) |
| `/crew:off` | Tắt mọi vai trò, giữ lớp chung |
| `/crew:install be,qa public` | Cài đầy đủ như lệnh terminal: tải đúng bản tag về `~/.gc` rồi cài. Thêm `local` thay `public` để cài vào dự án, thêm `dry-run` để xem trước |
| `/crew:uninstall public` | Gỡ (`local` hoặc `public`, thêm `dry-run` để xem trước). Cần có `~/.gc` (có sau khi chạy `/crew:install`) |
| `/crew:auto` (thêm `--all`, một mã phòng hoặc một vai trò) | Kiểm tra điều kiện, liệt kê phòng ban đã cài chạy agent tự động (đã cài local, có việc trong `TASKS.md`, có gói quản trị, có tmux nếu mở nhiều session) rồi **in** lệnh `cc-auto ...` để bạn chạy trong terminal. Ứng dụng không mở được phiên Claude Code mới, nên lệnh này không tự khởi động agent |
| `/crew:update` | Cập nhật lên tag mới nhất (thêm `check` để chỉ xem, `dry-run` để xem trước, `local`/`public` để chọn kiểu) |
| `/crew:doctor` | Kiểm tra sức khoẻ cài đặt (cần có `~/.gc`) |

Tên gọi ngắn `be`, `qa`... trùng với lệnh terminal `cc-be`, `cc-qa`.

## Đổi vai trò

Gõ `/crew:qa`, rồi `/reload-plugins` để áp dụng ngay; nếu ứng dụng chưa có `/reload-plugins` thì mở session mới. Vai trò được lưu trong `.claude/settings.local.json` của dự án (file cá nhân, không commit).

## Khác với terminal ở đâu

| | Terminal (`cc-be`) | Ứng dụng (`/crew:be`) |
| --- | --- | --- |
| Mở session riêng cho vai trò | Có | Không, vai trò = plugin được bật cho dự án |
| Hook và scope của vai trò | Có | Có |
| `permissions` riêng trong `settings.json` của vai trò | Có (nạp qua `--settings`) | Chưa chắc (tài liệu không nói rõ). Muốn chắc thì cài thêm `/crew:install <vai trò> local` để quy tắc cấm nằm trong `.claude/settings.json` của dự án |
| Chạy agent tự động (`cc-auto`) | Có | Không |

Mức bảo vệ cao nhất vẫn là gói quản trị (`--admin`) vì áp dụng cho mọi session, kể cả ứng dụng.

## Thử tay lần đầu

Chưa kiểm được trong ứng dụng, cần ai đó thử và ghi lại kết quả:

- [ ] `/crew:status` hiện ra và chạy được (lệnh `!` chạy script).
- [ ] Gõ `/crew:` thấy đủ lệnh; AI không tự gọi được chúng.
- [ ] `/crew:qa` ghi được `.claude/settings.local.json` (hook chặn sửa `.claude/` không chặn nhầm lệnh này).
- [ ] Sau `/reload-plugins` (hoặc session mới), gõ `/` chỉ thấy skill của vai trò đã bật; `/hooks` thấy hook của vai trò.
- [ ] Nhờ AI đọc `.env` và sửa file ngoài vùng của vai trò: bị chặn.
- [ ] `/crew:install be public dry-run` chạy được (cần mạng và `git`).

Nếu một mục không đạt, ghi lại và báo để chỉnh. Nếu tên gọi trần `/cc-be` (không có `crew:`) chạy được thì cũng ghi lại; tài liệu Claude Code không bảo đảm điều này.

[← Về README](../README.md)
