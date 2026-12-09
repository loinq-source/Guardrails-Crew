# Changelog

## Chưa phát hành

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
