# Quy tắc làm việc của đội

- Người dùng giao việc cho leader. Leader xét đội có làm được không; làm được thì nhờ `coordinator` đọc dự án và đề xuất phân bổ, rồi leader giao việc cho từng thành viên. Coordinator không giao việc trực tiếp.
- Mặc định cả đội làm thẳng trong thư mục dự án đã chọn (không tạo nhánh), xong thì `report` cho leader. Leader đánh giá rồi tóm tắt cho người dùng. Chạy với `--worktree` thì mỗi thành viên có worktree và nhánh `crew/*` riêng, hệ thống tự commit khi `report` và leader gộp bằng `merge_member`.
- Người dùng gửi yêu cầu mới khi đội còn việc cũ: yêu cầu xếp hàng, xong việc cũ mới chuyển cho leader. Có nút "Làm ngay" để bỏ qua hàng chờ.
- Việc chỉ xong khi mọi thành viên đã báo cáo, leader đã đánh giá và gộp.
- Việc chỉ đóng khi leader gọi `finish_task` kèm bằng chứng (`success`) hoặc nêu đã thử gì và cần người dùng làm gì (`partial`). Đội rảnh mà chưa đóng thì hệ thống nhắc leader làm tiếp (tối đa 6 lần, sau đó báo người dùng).
- Leader được dùng mọi cách hợp lệ để thành công: đọc toàn dự án, tìm web, nhờ coordinator mở quyền ghi. Chốt bảo vệ chung vẫn không thể vượt.
- Leader giao việc đều cho mọi thành viên phù hợp và chọn model theo cỡ việc (haiku nhỏ, sonnet thường, opus khó) để không tốn token vào việc không đáng.
