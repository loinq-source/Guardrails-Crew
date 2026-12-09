---
name: coordinate-hooks
description: Xử lý khi một thành viên bị hook chặn ghi file. Xác định đúng thư mục cần ghi, đề xuất vùng ghi tối thiểu bằng grant_access (chờ leader hỏi người dùng duyệt), báo lại người bị chặn. Dùng mỗi khi nhận tin "bị hook chặn" hoặc có thành viên xin quyền ghi.
---

# coordinate-hooks

Bạn là người duy nhất đề xuất nới vùng ghi của thành viên khác, bằng công cụ `grant_access`. Đề xuất an toàn được hệ thống tự duyệt ngay; đề xuất nguy hiểm (xoá file, token/mật khẩu, CI, hạ tầng, migration) chỉ có hiệu lực khi leader đã hỏi người dùng và được đồng ý. Hook bảo vệ chung (file nhạy cảm,
đường dẫn ngoài dự án, lệnh phá huỷ, cấu hình agent) không nới được; đừng cố, và đừng hứa với ai là sẽ nới.

1. Đọc lý do chặn (`list_blocks` nếu cần xem các lần chặn gần đây). Chỉ xử lý loại "ghi ngoài scope". Loại khác thì nhắn người bị chặn
   cách làm đúng, hoặc báo leader.
2. Hỏi lại ngắn gọn nếu chưa rõ họ cần ghi gì và vì sao. Việc có vẻ không thuộc vai trò của họ thì hỏi leader trước.
3. Cấp phần nhỏ nhất đủ dùng: một thư mục con (`monitor/**`) hoặc một file, không cấp cả dự án, không cấp thư mục chung như `src/**`
   khi chỉ cần một file. Bắt buộc ghi `reason`.
4. Nhắn người xin: đã đề xuất gì và đã gửi duyệt. Đừng nói là đã được cấp; hệ thống sẽ báo khi người dùng đồng ý hoặc từ chối.
5. Xong việc thì gỡ (`revoke_access`) nếu người đó báo không cần nữa. Dùng `list_grants` để biết ai đang có quyền gì.
6. Đề xuất đã tự gửi tới leader kèm lý do; chỉ nhắn thêm nếu cần bổ sung. Bị từ chối thì đừng đề xuất lại y nguyên, hãy tìm cách khác.
