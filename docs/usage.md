# Dùng hằng ngày

Cho thành viên (mở session theo role), cách chạy agent tự động, và việc leader làm hằng ngày.

## Dùng hằng ngày (thành viên)

Mở dự án đã cài, thêm wrapper vào `PATH` một lần:

```bash
export PATH="$PWD/.claude/bin:$PATH"
```

Mở Claude Code theo vai trò của bạn:

| Vai trò | Lệnh | Vai trò | Lệnh |
| --- | --- | --- | --- |
| Backend | `cc-be` | BA / Product Owner | `cc-ba` |
| Frontend | `cc-fe` | UI/UX Designer | `cc-ux` |
| Mobile | `cc-mb` | Data analyst | `cc-da` |
| QA / Tester | `cc-qa` | Tech writer | `cc-doc` |
| DevOps / SRE | `cc-ops` | PM / Scrum master | `cc-pm` |
| Security | `cc-sec` | Support / CS | `cc-cs` |
| DBA / Data engineer | `cc-db` | Tech lead / Reviewer | `cc-lead` |

Mỗi lệnh mở Claude Code kèm đúng plugin và bảng quyền của role, đặt tên session theo role. Tắt session là hết hiệu lực, không ảnh hưởng session khác. Tham số thêm được chuyển thẳng cho `claude`, ví dụ `cc-be --resume`.

Cách khác: trong Claude Code, `/plugin marketplace add <org>/guardrails-crew` rồi `/plugin install role-backend@guardrails-crew`.

**Trong session:**

- Gõ `/` chỉ thấy skill của role bạn (gọi dạng `/role-backend:new-endpoint`) và `/verify`.
- Gõ `/hooks` để xem hook đang chạy, `/permissions` để xem quyền hiệu lực.
- Chỉ được ghi trong vùng scope của role (bảng ở [hướng dẫn từng role](role-guides/README.md)). Ngoài scope chỉ được đọc hoặc bị cấm hẳn.
- Trước khi commit, chạy `/verify`; cổng `verify-before-commit` sẽ chạy lại toàn bộ kiểm tra và chặn commit chưa đạt.
- Việc cần người quyết (cần đọc file nhạy cảm, yêu cầu mơ hồ, xoá dữ liệu, cần sửa ngoài scope): ghi vào `QUESTIONS.md` gồm cần gì, cho việc nào, vì sao. Không dán secret vào prompt: hook sẽ chặn prompt chứa API key, token, mật khẩu.
- Cần cấu hình thì đọc `.env.example`, không đọc `.env`. Test chạy bằng giá trị giả.

## Chạy agent tự động

Agent tự lấy việc trong `TASKS.md`, tự sửa, tự commit và mở Pull Request. Chạy trên máy hoặc container dành riêng (không phải laptop cá nhân), bằng user không phải root, sau khi đã cài gói quản trị.

1. Leader viết việc vào `TASKS.md` (mỗi việc một dòng `- [ ] ...`). Việc mơ hồ hoặc rủi ro cao (xoá dữ liệu, đổi hạ tầng) không giao cho agent.
2. Mở session tự động:

   ```bash
   cc-auto            # chỉ lớp chung
   cc-auto backend    # kèm role backend
   ```

   `cc-auto` chạy `doctor` trước (không đạt thì không chạy), bật `GUARDRAILS_AUTO=1`, tạo worktree mới `auto-<ngày-giờ>`, bật chế độ quyền "auto" và đặt tên session. Không dùng chế độ bỏ qua toàn bộ quyền.
3. Giao việc: *"Làm lần lượt các việc trong TASKS.md theo quy trình trong CLAUDE.md"*.

Vòng làm việc của agent:

1. Lấy việc `- [ ]` đầu tiên trong `TASKS.md`.
2. Code trên nhánh `agent/<tên-việc>`; hook lint chạy sau mỗi lần sửa.
3. Chạy `/verify`, còn lỗi thì sửa tiếp.
4. `git add` đúng file rồi `git commit`; hook `verify-before-commit` kiểm tra lại, chưa đạt thì chặn và trả lỗi.
5. Đánh dấu `- [x]`, push lên nhánh `agent/*`, mở Pull Request. Không merge, không push lên main.
6. Hook `continue-backlog` thấy còn việc (hoặc còn thay đổi chưa commit) thì không cho dừng.

Agent dừng khi: hết việc; có file `STOP_AGENT` ở gốc worktree; bị chặn liên tiếp quá ngưỡng (mặc định 5 lần); có sự cố (cố đụng vào hook hoặc cấu hình); bộ hook sai dấu vân tay. Claude Code tự ngắt nếu bị giữ lại 8 lần liên tiếp mà không làm thao tác nào. Dừng chủ động: tạo file `STOP_AGENT` hoặc bấm Esc. Gói claude.ai có thể tự chờ và làm tiếp khi hạn mức reset nếu máy còn thức; nếu trả tiền theo API thì đặt trần chi phí cho mỗi lần chạy.

## Việc của leader hằng ngày

| Việc | Cách làm | Tần suất |
| --- | --- | --- |
| Giao việc | Duyệt `TASKS.md` trước khi agent chạy | Hằng ngày |
| Xử lý hàng đợi câu hỏi | Đọc `QUESTIONS.md`: cung cấp giá trị giả hoặc đã làm sạch, tự làm phần đó, hoặc huỷ việc. Không mở quyền đọc secret cho agent | Hằng ngày |
| Review và merge | Review Pull Request của agent; chỉ leader hoặc người được giao mới merge | Hằng ngày |
| Giám sát | Đọc `.claude/crew-state/audit.jsonl` (mọi lệnh và file Claude đã đụng tới, các lần bị chặn); chú ý lần cố đọc file nhạy cảm, bị chặn nhiều, chi phí tăng | Hằng tuần |
| Quản lý cấu hình | Mọi thay đổi quyền, hook, role đi qua Pull Request leader duyệt (CODEOWNERS) | Khi có thay đổi |
| Danh tính và secret | Tài khoản bot GitHub riêng với token quyền tối thiểu (chỉ push nhánh `agent/*`, hết hạn ngắn); secret để trong secret manager | Hằng tháng |

Thông báo cho leader: mọi sự kiện (câu hỏi mới, agent dừng, sự cố, lệch dấu vân tay) được ghi vào `.claude/crew-state/notifications.log`. Đặt `GUARDRAILS_NOTIFY_WEBHOOK` (URL https của Slack incoming webhook) để gửi thêm lên Slack.

[← Về README](../README.md)
