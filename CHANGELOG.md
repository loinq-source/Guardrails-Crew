# Changelog

## Chưa phát hành

- Leader giao việc đều (kết quả mỗi lần giao có dòng "Việc đã giao" và người ít việc nhất) và chọn model AI cho từng thành viên theo cỡ việc (`set_model` hoặc `model` khi giao việc): việc nhỏ dùng haiku, việc thường sonnet, việc khó opus, đổi áp dụng từ lượt kế tiếp bằng `--resume`; model hiện trên thẻ thành viên.
- Leader phải làm tới khi thành công 100% mới được dừng: công cụ `finish_task` (success cần bằng chứng, partial cần nêu đã thử gì và cần gì) là cách duy nhất đóng việc và báo kết quả; đội rảnh mà chưa đóng thì hệ thống nhắc leader làm tiếp (tối đa 6 lần). Yêu cầu mới vẫn xếp hàng đến khi việc cũ được đóng.
- Quyền ghi an toàn được tự duyệt thay trưởng nhóm; chỉ quyền nguy hiểm (xoá file, token/mật khẩu, CI, hạ tầng, migration, mẫu rộng) mới phải hỏi người dùng. Sửa nút Đồng ý/Từ chối không hoạt động (thiếu header), ô nhập không còn thanh trượt.
- Ô nhập tin là khung nhiều dòng tự giãn (Enter gửi, Shift+Enter xuống dòng) nên thấy hết nội dung đang gõ; tin trong khung chat dài quá 3 dòng tự rút gọn kèm nút "Xem thêm" / "Rút gọn".
- Đổi bố cục thư mục theo đội ccp: `monitor/` (ứng dụng + giao diện), `.claude/{agents,skills,hooks,team.settings.json}`, `context/`, `later/`, `CLAUDE.md`, `SETUP.md`. Vai trò khai báo trong `.claude/agents/<vai>.md`; bỏ các plugin riêng từng vai và 16 bản sao `guardlib.py`. Gói Python đổi tên `crewhub` thành `monitor` (lệnh `crewhub` giữ nguyên).
- Bộ nhớ đội `<dự án>/.crewhub/memory/team-memory.md`: hệ thống tự ghi yêu cầu và báo cáo, leader ghi thêm bằng `remember`, lần chạy sau leader được nạp để nhớ lần trước.
- Cấp quyền ghi phải qua người dùng: điều phối chỉ đề xuất; trưởng nhóm duyệt (`approve_access`/`deny_access`) nhưng hệ thống chỉ chấp nhận sau khi trưởng nhóm đã hỏi và người dùng đã trả lời; người dùng cũng có nút Đồng ý/Từ chối trên giao diện.
- Thành viên có giới tính, tính cách và giọng nói riêng, hiển thị bằng chức danh (không đặt tên người); hỗ trợ tiếng Việt, English và 日本語.
- Màn hình chào chọn ngôn ngữ và cách gọi người dùng, kèm kiểm tra sẵn sàng; lệnh `crewhub check`; cờ `--lang`, `--manager`.
- Giọng nói đọc to câu mở đầu của mỗi tin (giọng trình duyệt).
- Cài đặt đội: bật/tắt skill và công cụ web cho từng thành viên, thi hành bằng hook `crewhub.guard`.
- Thành viên "Điều phối thành viên": cấp thêm vùng ghi tối thiểu cho người bị hook scope chặn; hook Stop không còn bắt tự commit (hub tự commit khi báo cáo); công cụ lint/test chưa cài không còn bị tính là lỗi.
- Yêu cầu mới của người dùng xếp hàng chờ khi đội còn việc cũ.
- Xưng hô tiếng Việt theo cấp bậc: trưởng nhóm là nam, xưng "em" với người dùng.
- Sửa lỗi khung chat nháy liên tục (chỉ cập nhật phần thay đổi).
- Giao diện mới: chế độ 3D, đóng/mở khung chat, báo đang soạn, tab "Phiên Claude" xem luồng chạy của từng thành viên.

## 1.0.0

Bản đầu tiên: ứng dụng web điều phối đội Claude Code theo phòng ban (dev, product, data, support). Mỗi thành viên là một tiến trình `claude` riêng trong worktree riêng, có hook, quyền và skill theo vai trò; leader chia việc, nhận báo cáo, gộp nhánh và báo lại người dùng.
