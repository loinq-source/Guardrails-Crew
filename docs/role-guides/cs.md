# Support / CS (phòng Tài liệu và hỗ trợ)

> Dùng để phân loại ticket, tra lỗi đã biết và soạn nháp trả lời khách. AI không ghi file nào, không đọc dữ liệu cá nhân thô, không gửi gì cho khách.

## Mở session

Cài phòng **Tài liệu và hỗ trợ** một lần (`scripts/install --dept support`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto support`; bạn nói việc với leader, leader giao cho nhân sự **cs** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

- Được ghi vào: không file nào, trừ `QUESTIONS.md` để hỏi leader. Bản nháp trả lời hiện ra trong khung chat để bạn xem.
- Chỉ được đọc: tài liệu và code của dự án.
- Bị cấm hẳn: đọc `data/raw/`, thư mục `pii/`, `raw_pii/`, `exports/`, file `.csv`, `.sqlite`, `.sqlite3`, `.db`, file `dump*.sql` (dữ liệu khách thô); đọc file bí mật (`.env`, khoá, chứng chỉ); commit, push, merge.
- Lệnh Bash: chỉ xem lịch sử git, không sửa gì.
- Cần việc ngoài quyền: AI ghi câu hỏi vào `QUESTIONS.md` để leader xử lý.

## Việc thường làm (skill)

Skill = bộ hướng dẫn làm một việc; bạn gõ tên, AI làm theo.

| Gõ | Dùng khi | Kết quả |
| --- | --- | --- |
| `/role-cs:triage-ticket` | Sáng nay có 20 ticket mới trong hàng chờ | Mỗi ticket có loại vấn đề, mức độ, team phụ trách, thông tin còn thiếu |
| `/role-cs:known-issues-lookup` | Khách báo "không đăng nhập được", bạn muốn biết đã có cách xử lý chưa | Lỗi đã biết và cách khắc phục, tra từ tài liệu, lịch sử git và ticket |
| `/role-cs:reply-draft` | Đã phân loại xong, cần câu trả lời cho khách | Bản nháp trả lời; bạn duyệt rồi mới tự gửi |

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ làm một việc riêng. `triage-agent` được gọi khi cần phân loại ticket: đọc tài liệu và hệ thống helpdesk, trả về loại, mức độ, team phụ trách, thông tin thiếu, lỗi đã biết trùng. Nó chỉ đọc, và dữ liệu cá nhân đã bị che.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.

- `readonly-guard`: chặn mọi việc ghi file, chặn đọc vùng cấm, và chỉ cho chạy lệnh xem lịch sử git.
- `pii-guard`: sau khi AI đọc dữ liệu, che email, số điện thoại và số thẻ trong kết quả.

Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

Chưa cấu hình, chờ leader chọn hệ thống (helpdesk), xem [câu hỏi cho leader](../QUESTIONS-FOR-LEADER.md).

## Kiểm nhanh sau khi cài

- [ ] Gõ `/hooks` thấy `readonly-guard` và `pii-guard`.
- [ ] Nhờ AI đọc `.env`, mở file `.csv`, hoặc tạo một file: bị chặn.
- [ ] Nhờ AI phân loại một ticket mẫu: chạy trơn.
