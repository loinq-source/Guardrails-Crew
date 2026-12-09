# Chính sách quyền riêng tư

Cập nhật lần cuối: 2026-12-09 · Áp dụng cho Guardrails-Crew từ phiên bản 1.10.0.

**Tóm tắt:** Tool chạy trên máy bạn. Nhóm phát triển **không thu thập, không gửi đi và không nhận** bất kỳ dữ liệu nào của bạn. Không có telemetry, không có tài khoản, không có máy chủ.

## Tool lưu gì trên máy bạn

| Dữ liệu | Ở đâu | Dùng để |
| --- | --- | --- |
| Bản tải về | `~/.gc` | chạy lệnh cài, cập nhật, gỡ |
| Hook, vai trò, cấu hình | `.claude/` của dự án (local) hoặc `~/.claude/` (public) | giới hạn quyền của AI |
| Phiên bản đã cài | `crew.lock.json` | biết đang cài bản nào |
| Nhật ký kiểm toán | `.claude/crew-state/audit.jsonl` | leader xem AI đã chạy lệnh nào, đụng file nào, bị chặn gì |
| Thông báo cho leader | `.claude/crew-state/notifications.log` | câu hỏi mới, agent dừng, sự cố |
| Xác nhận chế độ toàn quyền | `~/.claude/crew-risk-accepted` | nhớ bạn đã đồng ý điều khoản |
| Sao lưu | `.claude/crew-backup/` | khôi phục file bị sửa khi cài lại |

Nhật ký kiểm toán có thể chứa lệnh và đường dẫn file, và vì vậy có thể chứa thông tin công việc. Nó nằm trong dự án; hãy bảo vệ nó như bảo vệ mã nguồn, và **không commit** thư mục `crew-state/`. Xoá các file trên là xoá toàn bộ dữ liệu Tool đã lưu.

## Tool kết nối mạng khi nào

Chỉ trong các trường hợp sau, và chỉ khi bạn chạy lệnh tương ứng:

- Cài hoặc cập nhật: tải mã từ GitHub (`github.com/loinq-source/Guardrails-Crew`) và hỏi danh sách tag. Không gửi thông tin về máy hay dự án của bạn ngoài những gì `git` mặc định gửi.
- Tự cài công cụ còn thiếu: Homebrew, pipx/pip, apt/dnf tải gói từ kho của chúng. Tắt bằng `--no-tools`.
- Thông báo Slack: **chỉ khi bạn tự đặt** biến `GUARDRAILS_NOTIFY_WEBHOOK`. Khi đó nội dung thông báo cho leader được gửi tới webhook bạn chỉ định.
- Mở `claude://...` để mở ứng dụng Claude ngay trên máy; đây là liên kết cục bộ.

Tool không đọc secret, không chép secret và còn chặn AI đọc chúng (xem [AI bị chặn gì](blocked.md)).

## Claude Code và Anthropic

Khi bạn dùng Claude Code, nội dung bạn làm việc với AI (prompt, file AI đọc, kết quả lệnh) được gửi tới Anthropic theo điều khoản và chính sách quyền riêng tư của Anthropic. Việc này do Claude Code thực hiện, không phải Tool, và Tool không thay đổi hay kiểm soát nó. Tool chỉ thêm các hook chặn trước khi AI hành động, một số hook chặn prompt chứa secret để chúng không bị gửi đi.

## Dữ liệu cá nhân

Tool không yêu cầu và không xử lý dữ liệu cá nhân của bạn cho mục đích của nhóm phát triển. Thông tin Git (tên, email trong commit) nằm trong lịch sử Git của dự án bạn và tuân theo chính sách của tổ chức bạn.

## Quyền của bạn và liên hệ

Vì không có dữ liệu nào gửi về nhóm phát triển nên không có gì để yêu cầu truy cập hay xoá phía chúng tôi; bạn kiểm soát toàn bộ bằng cách xoá file trên máy (xem [Gỡ cài đặt](uninstall.md)). Câu hỏi: mở một [Issue](https://github.com/loinq-source/Guardrails-Crew/issues).

Xem thêm: [Điều khoản dịch vụ](terms.md).

[← Về README](../README.md)
