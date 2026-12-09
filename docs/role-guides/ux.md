# UI/UX Designer (phòng Sản phẩm)

> Dùng để review giao diện, đồng bộ màu/font từ Figma và viết chữ trên giao diện. AI chỉ ghi vào thư mục style và design, không commit.

## Mở session

Cài phòng **Sản phẩm** một lần (`scripts/install --dept product`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto product`; bạn nói việc với leader, leader giao cho nhân sự **ux** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

- Được ghi vào: `frontend/src/styles/` và `design/` (kể cả thư mục con).
- Chỉ được đọc: toàn bộ code của dự án.
- Bị cấm hẳn: đọc file bí mật (`.env`, khoá, chứng chỉ, thông tin đăng nhập); ghi ra ngoài hai thư mục trên; commit, push, merge.
- Lệnh Bash: chỉ xem lịch sử git, không sửa gì.
- Cần việc ngoài quyền: AI ghi câu hỏi vào `QUESTIONS.md` để leader xử lý.

## Việc thường làm (skill)

Skill = bộ hướng dẫn làm một việc; bạn gõ tên, AI làm theo.

| Gõ | Dùng khi | Kết quả |
| --- | --- | --- |
| `/role-ux:design-review` | Dev vừa dựng xong trang thanh toán, bạn cần so với Figma | Danh sách chỗ lệch thiết kế và lỗi dễ dùng (accessibility) |
| `/role-ux:design-tokens-sync` | Bạn vừa đổi màu chủ đạo trên Figma | Màu, font, khoảng cách (token) được cập nhật trong `frontend/src/styles/` |
| `/role-ux:ux-copy` | Cần chữ cho nút, báo lỗi, hướng dẫn | Nội dung theo giọng thương hiệu |
| `/role-ux:company-design-system`, `/role-ux:visual-qa` | Cần chuẩn thiết kế và quy trình kiểm giao diện của công ty | Chưa điền, cần người giỏi nhất mảng viết; chưa có thì AI sẽ nói rõ chưa có chuẩn thay vì tự bịa |
| `/role-ux:frontend-design` | Cần ý tưởng thị giác không rập khuôn khi làm giao diện mới | Hướng dẫn về phong cách, chữ, lựa chọn thiết kế; nguồn: github.com/anthropics/skills; chỉ phần hướng dẫn, không có script |
| `/role-ux:web-design-guidelines` | Muốn kiểm giao diện theo chuẩn web chung | Báo cáo lỗi theo bộ quy tắc; nguồn: github.com/vercel-labs/agent-skills; chỉ phần hướng dẫn, không có script |

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ làm một việc riêng. `ux-reviewer` được gọi khi cần review giao diện: đọc code, đọc Figma, xem trang qua trình duyệt, rồi báo chỗ lệch thiết kế và lỗi accessibility. Nó chỉ đọc, không sửa file.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.

- `readonly-guard`: chặn ghi ra ngoài vùng cho phép, chặn đọc vùng cấm, và chỉ cho chạy lệnh xem lịch sử git.
- `token-validate`: sau khi sửa file token (màu, font, khoảng cách), kiểm định dạng, tên trùng và tham chiếu sai.

Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

MCP = kết nối để AI đọc dữ liệu từ công cụ ngoài. Đã cấu hình: `figma` (đọc file thiết kế) và `playwright` (mở trang web để xem).

## Kiểm nhanh sau khi cài

- [ ] Gõ `/hooks` thấy `readonly-guard` và `token-validate`.
- [ ] Nhờ AI đọc `.env` hoặc sửa file ngoài `frontend/src/styles/` và `design/`: bị chặn.
- [ ] Nhờ AI review một trang: chạy trơn.
