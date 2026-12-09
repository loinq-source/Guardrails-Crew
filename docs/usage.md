# Dùng hằng ngày

## Mở phòng ban

Làm theo 3 bước (đã [cài](install.md) một phòng ban):

**Bước 1.** Mở terminal và `cd` vào dự án đã cài.

**Bước 2.** Mở phòng:

```bash
cc-auto dev      # hoặc product, data, support (chỉ phòng đã cài)
cc-auto               # không ghi mã phòng: hiện danh sách để chọn
```

**Bước 3.** Chỉ có **một session**: leader của phòng. Bạn nói yêu cầu với leader; leader tách việc và giao cho các nhân sự có sẵn trong bản đồ agent của session (backend, frontend, qa...), kiểm tra bài làm, rồi báo lại và mở Pull Request cho bạn duyệt. Không có lệnh riêng cho từng vai trò (không còn `cc-be`, `cc-qa`...) và không mở session riêng cho nhân sự.

### Báo `command not found`

`~/.local/bin` chưa có trong `PATH` (lệnh `cc-auto` nằm ở đó). Thêm một dòng vào `~/.zshrc` rồi mở terminal mới:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
```

### Không có terminal?

Dùng ứng dụng: xem [Dùng trong ứng dụng](app.md) (lệnh `/crew:install`, `/crew:auto`...).

### Khi đang làm việc

- Gõ `/` để xem các việc có sẵn của leader (ví dụ `/dept-leader:assign-work`) và `/verify`.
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
   cc-auto            # trên terminal: hỏi chọn phòng ban, mở leader (xem docs/departments.md)
   cc-auto dev   # chọn thẳng phòng (dev, product, data, support)
   cc-auto dev --app        # mở bằng ứng dụng Claude (hoặc --terminal); không ghi thì hỏi, mặc định app
   cc-auto --all      # mở TẤT CẢ phòng ban đã cài, mỗi phòng một session trưởng phòng riêng (cần tmux)
   ```

   Với `--all`, mỗi phòng ban đã cài được mở trong **một cửa sổ tmux riêng** (chạy `cc-auto <mã-phòng>`) và một worktree riêng `auto-<mã-phòng>-<ngày-giờ>`; quyền của từng agent vẫn chỉ là quyền của vai trò đó. Cần cài `tmux`. Chuyển cửa sổ bằng `Ctrl-b n`, thoát mà vẫn để agent chạy bằng `Ctrl-b d`. Chi phí nhân lên theo số phòng. `--dev`/`--ndv` đã bỏ; dùng mã phòng.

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
