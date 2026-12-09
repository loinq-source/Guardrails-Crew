# Dùng hằng ngày

## Thành viên: mở Claude Code theo vai trò

Lệnh cài đã tạo sẵn các lệnh `cc-*` trong `~/.local/bin`, nên chỉ cần gõ. Đứng trong dự án đã cài (bản local) hoặc ở bất kỳ đâu (bản public). Nếu máy báo `command not found`, `~/.local/bin` chưa có trong `PATH`: thêm `export PATH="$HOME/.local/bin:$PATH"` vào `~/.zshrc` rồi mở terminal mới (lệnh cài cũng hỏi giúp việc này khi chạy trực tiếp trên terminal).

Rồi mở bằng lệnh của vai trò bạn: (dùng lệnh teminal)


| Vai trò            | Lệnh    | Vai trò             | Lệnh     |
| --------------------- | ---------- | ---------------------- | ----------- |
| Backend             | `cc-be`  | BA / Product Owner   | `cc-ba`   |
| Frontend            | `cc-fe`  | UI/UX Designer       | `cc-ux`   |
| Mobile              | `cc-mb`  | Data analyst         | `cc-da`   |
| QA / Tester         | `cc-qa`  | Tech writer          | `cc-doc`  |
| DevOps / SRE        | `cc-ops` | PM / Scrum master    | `cc-pm`   |
| Security            | `cc-sec` | Support / CS         | `cc-cs`   |
| DBA / Data engineer | `cc-db`  | Tech lead / Reviewer | `cc-lead` |

Mỗi lệnh mở Claude Code với đúng quyền của vai trò. Tắt session là hết hiệu lực, không ảnh hưởng người khác. Bạn có thể thêm tham số cho `claude`, ví dụ `cc-be --resume`.

Dùng ứng dụng (không có terminal)? Xem [Dùng trong ứng dụng](app.md): lệnh `/crew:be`, `/crew:qa`...

Cách khác: trong Claude Code gõ `/plugin marketplace add <org>/guardrails-crew`, rồi `/plugin install role-backend@guardrails-crew`.

### Khi đang làm việc

- Gõ `/` để xem các việc có sẵn của vai trò bạn (ví dụ `/role-backend:new-endpoint`) và `/verify`.
- Gõ `/hooks` xem các bước kiểm tra tự động đang chạy; `/permissions` xem quyền hiện có.
- AI chỉ **ghi** được trong vùng của vai trò. Ngoài vùng đó chỉ được đọc hoặc bị cấm. Xem vùng của từng vai trò ở [hướng dẫn vai trò](role-guides/README.md).
- Trước khi commit, chạy `/verify`. Cổng kiểm tra trước commit sẽ chạy lại và chặn nếu chưa đạt.
- Việc cần người quyết (cần đọc file bí mật, yêu cầu chưa rõ, muốn xoá dữ liệu, cần sửa ngoài vùng): AI ghi vào `QUESTIONS.md` (cần gì, cho việc nào, vì sao) rồi làm việc khác.
- Đừng dán secret vào prompt: prompt chứa API key, token hay mật khẩu bị chặn.
- Cần biết cấu hình thì đọc `.env.example`, không đọc `.env`. Test chạy bằng giá trị giả.

## Chạy agent tự động

Agent tự lấy việc trong `TASKS.md`, làm, commit và mở Pull Request. Chỉ chạy trên máy hoặc container dành riêng (không phải laptop cá nhân), bằng user không phải root, sau khi đã cài gói quản trị.

1. Leader ghi việc vào `TASKS.md`, mỗi việc một dòng `- [ ] ...`. Việc mơ hồ hoặc rủi ro cao (xoá dữ liệu, đổi hạ tầng) không giao cho agent.
2. Mở session tự động:

   ```bash
   cc-auto            # chỉ lớp bảo vệ chung
   cc-auto backend    # kèm vai trò backend
   cc-auto --all      # mỗi vai trò đã cài một session riêng
   cc-auto --dev      # chỉ các vai trò viết code (backend, frontend, mobile, qa, devops, security, dba, lead)
   cc-auto --ndv      # chỉ các vai trò không viết code (ba, ux, da, doc, pm, cs)
   ```

   Với `--all`, `--dev`, `--ndv`, mỗi vai trò đã cài (trong `crew.lock.json`) được mở trong **một cửa sổ tmux riêng** và một worktree riêng `auto-<vai-trò>-<ngày-giờ>`; quyền của từng agent vẫn chỉ là quyền của vai trò đó, không gộp lại. Cần cài `tmux`. Chuyển cửa sổ bằng `Ctrl-b n`, thoát mà vẫn để agent chạy bằng `Ctrl-b d`. Lưu ý: nhiều agent cùng đọc `TASKS.md` có thể nhận trùng một việc, và chi phí nhân lên theo số vai trò; nên ghi rõ việc nào của vai trò nào.

   `cc-auto` chạy `doctor` trước (không đạt thì không chạy), tạo worktree mới `auto-<ngày-giờ>` và bật chế độ quyền "auto".
3. Giao việc: *"Làm lần lượt các việc trong TASKS.md theo quy trình trong CLAUDE.md"*.

Mỗi vòng agent làm như sau:

1. Lấy việc `- [ ]` đầu tiên trong `TASKS.md`.
2. Code trên nhánh `agent/<tên-việc>`; lint chạy sau mỗi lần sửa.
3. Chạy `/verify`, còn lỗi thì sửa tiếp.
4. Commit; cổng kiểm tra chạy lại, chưa đạt thì chặn và trả lỗi.
5. Đánh dấu `- [x]`, push lên nhánh `agent/*`, mở Pull Request. **Không merge, không push lên `main`.**
6. Còn việc hoặc còn thay đổi chưa commit thì không cho dừng.

Agent **dừng** khi: hết việc; có file `STOP_AGENT` ở gốc worktree; bị chặn liên tiếp quá ngưỡng (mặc định 5 lần); có sự cố (cố đụng vào hook hay cấu hình); bộ hook sai dấu vân tay. Muốn dừng chủ động: tạo file `STOP_AGENT` hoặc bấm Esc. Nếu trả tiền theo API, nên đặt trần chi phí cho mỗi lần chạy.

## Leader: việc hằng ngày


| Việc                  | Làm gì                                                                                                                                                                      | Khi nào           |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------- |
| Giao việc             | Duyệt `TASKS.md` trước khi agent chạy                                                                                                                                     | Hằng ngày        |
| Trả lời câu hỏi    | Đọc `QUESTIONS.md`: đưa giá trị giả, tự làm phần đó, hoặc huỷ việc. Không mở quyền đọc secret cho agent                                                   | Hằng ngày        |
| Review và merge       | Review Pull Request của agent; chỉ leader hoặc người được giao mới merge                                                                                             | Hằng ngày        |
| Giám sát             | Đọc `.claude/crew-state/audit.jsonl` (mọi lệnh và file AI đã đụng tới, các lần bị chặn). Chú ý lần cố đọc file bí mật, bị chặn nhiều, chi phí tăng | Hằng tuần        |
| Quản lý cấu hình   | Mọi thay đổi quyền, hook, vai trò đi qua Pull Request leader duyệt                                                                                                     | Khi có thay đổi |
| Tài khoản và secret | Dùng tài khoản bot GitHub riêng, quyền tối thiểu (chỉ push `agent/*`, hết hạn ngắn). Secret để trong secret manager                                              | Hằng tháng       |

Thông báo cho leader (câu hỏi mới, agent dừng, sự cố) được ghi vào `.claude/crew-state/notifications.log`. Đặt biến `GUARDRAILS_NOTIFY_WEBHOOK` (URL Slack incoming webhook, https) để gửi thêm lên Slack.

[← Về README](../README.md)
