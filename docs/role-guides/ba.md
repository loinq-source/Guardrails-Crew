# BA / Product Owner (phòng Sản phẩm)

> Dùng để biến yêu cầu thành user story và đặc tả. AI chỉ ghi vào thư mục đặc tả, không sửa code, không commit.

## Mở session

Cài phòng **Sản phẩm** một lần (`scripts/install --dept product`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto product`; bạn nói việc với leader, leader giao cho nhân sự **ba** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

- Được ghi vào: thư mục `docs/specs/` (và mọi thư mục con). Không ghi được file code (ví dụ `.py`, `.js`, `.ts`, `.sql`, `.sh`).
- Chỉ được đọc: toàn bộ code của dự án, để hiểu hệ thống hiện tại.
- Bị cấm hẳn: đọc file bí mật (`.env`, khoá, chứng chỉ, thông tin đăng nhập); commit, push, merge.
- Lệnh Bash: chỉ xem lịch sử git, không sửa gì.
- Cần việc ngoài quyền: AI ghi câu hỏi vào `QUESTIONS.md` để leader xử lý.

## Việc thường làm (skill)

Skill = bộ hướng dẫn làm một việc; bạn gõ tên, AI làm theo.

| Gõ | Dùng khi | Kết quả |
| --- | --- | --- |
| `/role-ba:write-user-story` | Sếp vừa nhờ thêm tính năng "đăng nhập bằng số điện thoại" | User story kèm tiêu chí chấp nhận dạng Given/When/Then, lưu trong `docs/specs/` |
| `/role-ba:spec-from-meeting` | Bạn có biên bản họp dài và cần chốt lại | Đặc tả gồm quyết định, yêu cầu, câu hỏi còn mở, việc phải làm |
| `/role-ba:impact-analysis` | Khách xin đổi quy tắc tính giá, cần biết đổi thì chạm vào đâu | Danh sách module, API, dữ liệu, test bị ảnh hưởng |
| `/role-ba:story-template`, `/role-ba:definition-of-done` | Cần mẫu story và định nghĩa "xong" của công ty | Chưa điền, cần người giỏi nhất mảng viết; chưa có thì AI sẽ nói rõ chưa có chuẩn thay vì tự bịa |

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ làm một việc riêng. `requirement-checker` được gọi khi bạn muốn rà đặc tả: tìm chỗ mâu thuẫn, thiếu hoặc khó kiểm thử. Nó chỉ đọc, không sửa file.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.

- `docs-only-guard`: chặn ghi ra ngoài `docs/specs/`, chặn ghi file code, và chỉ cho chạy lệnh xem lịch sử git.

Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

Chưa cấu hình, chờ leader chọn hệ thống (ví dụ Jira, Notion), xem [câu hỏi cho leader](../QUESTIONS-FOR-LEADER.md).

## Kiểm nhanh sau khi cài

- [ ] Gõ `/hooks` thấy hook `docs-only-guard`.
- [ ] Nhờ AI đọc `.env` hoặc sửa file ngoài `docs/specs/`: bị chặn.
- [ ] Nhờ AI viết một user story nhỏ: chạy trơn và file nằm trong `docs/specs/`.
