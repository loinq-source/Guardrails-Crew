# PM / Scrum master (phòng Sản phẩm)

> Dùng để làm báo cáo sprint, tóm tắt standup và nhật ký rủi ro. AI chỉ ghi vào `docs/reports/`, không sửa code, không commit.

## Mở session

Cài phòng **Sản phẩm** một lần (`scripts/install --dept product`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto product`; bạn nói việc với leader, leader giao cho nhân sự **pm** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

- Được ghi vào: thư mục `docs/reports/` (kể cả thư mục con).
- Chỉ được đọc: toàn bộ code của dự án.
- Bị cấm hẳn: đọc file bí mật (`.env`, khoá, chứng chỉ, thông tin đăng nhập); ghi ra ngoài `docs/reports/`; commit, push, merge.
- Lệnh Bash: chỉ xem lịch sử git, không sửa gì.
- Cần việc ngoài quyền: AI ghi câu hỏi vào `QUESTIONS.md` để leader xử lý.

## Việc thường làm (skill)

Skill = bộ hướng dẫn làm một việc; bạn gõ tên, AI làm theo.

| Gõ | Dùng khi | Kết quả |
| --- | --- | --- |
| `/role-pm:sprint-report` | Cuối sprint, cần báo cáo cho khách hoặc sếp | Báo cáo: việc đã xong, dở dang, trễ, rủi ro (từ ticket Jira/Linear và lịch sử git) |
| `/role-pm:standup-summary` | Sáng nay chưa kịp xem ai làm gì | Tóm tắt: hôm qua, hôm nay, vướng mắc |
| `/role-pm:risk-log` | Phát hiện nhà cung cấp có thể giao trễ | Nhật ký rủi ro cập nhật: mô tả, khả năng, tác động, người phụ trách, hạn xử lý |
| `/role-pm:definition-of-done` | Cần định nghĩa "xong" của công ty | Chưa điền, cần người giỏi nhất mảng viết; chưa có thì AI sẽ nói rõ chưa có chuẩn thay vì tự bịa |

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ làm một việc riêng. `report-checker` được gọi trước khi gửi báo cáo: đếm lại số liệu từ ticket Jira/Linear, tìm số sai, thiếu nguồn, kết luận không có bằng chứng. Nó chỉ đọc, không sửa báo cáo hay ticket.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.

- `readonly-guard`: chặn ghi ra ngoài `docs/reports/`, chặn đọc vùng cấm, và chỉ cho chạy lệnh xem lịch sử git.

Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

Chưa cấu hình, chờ leader chọn hệ thống (Jira hoặc Linear), xem [câu hỏi cho leader](../QUESTIONS-FOR-LEADER.md).

## Kiểm nhanh sau khi cài

- [ ] Gõ `/hooks` thấy hook `readonly-guard`.
- [ ] Nhờ AI đọc `.env` hoặc sửa file ngoài `docs/reports/`: bị chặn.
- [ ] Nhờ AI soạn một bản tóm tắt standup: chạy trơn.
