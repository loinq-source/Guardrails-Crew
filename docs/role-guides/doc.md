# Tech writer (phòng Tài liệu và hỗ trợ)

> Dùng để viết tài liệu API, hướng dẫn người dùng và changelog. AI chỉ ghi vào `docs/` và `README`, không ghi file code, không commit.

## Mở session

Cài phòng **Tài liệu và hỗ trợ** một lần (`scripts/install --dept support`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto support`; bạn nói việc với leader, leader giao cho nhân sự **doc** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

- Được ghi vào: thư mục `docs/` (kể cả thư mục con) và các file `README*`. Không ghi được file code (ví dụ `.py`, `.js`, `.ts`, `.sql`, `.sh`).
- Chỉ được đọc: toàn bộ code của dự án, để viết cho đúng.
- Bị cấm hẳn: đọc file bí mật (`.env`, khoá, chứng chỉ, thông tin đăng nhập); commit, push, merge.
- Lệnh Bash: chỉ xem lịch sử git, không sửa gì.
- Cần việc ngoài quyền: AI ghi câu hỏi vào `QUESTIONS.md` để leader xử lý.

## Việc thường làm (skill)

Skill = bộ hướng dẫn làm một việc; bạn gõ tên, AI làm theo.

| Gõ | Dùng khi | Kết quả |
| --- | --- | --- |
| `/role-doc:api-docs` | Team vừa thêm API mới hoặc đổi API cũ | Tài liệu API: mô tả, tham số, ví dụ, mã lỗi |
| `/role-doc:user-guide` | Tính năng "xuất báo cáo" mới ra mắt, khách cần biết cách dùng | Hướng dẫn theo từng bước: mục tiêu, các bước, kết quả mong đợi, lỗi thường gặp |
| `/role-doc:changelog` | Chuẩn bị phát hành hoặc cuối sprint | Changelog cho người dùng, soạn từ các thay đổi đã merge |
| `/role-doc:docs-style-guide`, `/role-doc:glossary` | Cần văn phong và bảng thuật ngữ của công ty | Chưa điền, cần người giỏi nhất mảng viết; chưa có thì AI sẽ nói rõ chưa có chuẩn thay vì tự bịa |
| `/role-doc:docx` | Cần xuất ra file Word (.docx) | Hướng dẫn tạo và sửa file Word; nguồn: github.com/anthropics/skills; chỉ phần hướng dẫn, không có script |

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ làm một việc riêng. `docs-reviewer` được gọi khi cần so tài liệu với code: tìm chỗ sai, cũ, thiếu, hoặc ví dụ không chạy được. Nó chỉ đọc, không sửa file.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.

- `docs-only-guard`: chặn ghi ra ngoài `docs/` và `README*`, chặn ghi file code, và chỉ cho chạy lệnh xem lịch sử git.
- `link-check`: sau khi sửa file Markdown, kiểm link nội bộ và mục lục (anchor) bị hỏng.

Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

MCP = kết nối để AI đọc dữ liệu từ công cụ ngoài. Đã cấu hình: `github` ở chế độ chỉ đọc; cần biến môi trường `GITHUB_MCP_TOKEN` (nhờ leader cấp).

## Kiểm nhanh sau khi cài

- [ ] Gõ `/hooks` thấy `docs-only-guard` và `link-check`.
- [ ] Nhờ AI đọc `.env` hoặc sửa một file code: bị chặn.
- [ ] Nhờ AI sửa một trang trong `docs/`: chạy trơn.
