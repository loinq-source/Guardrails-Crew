# Hook và quyền ghi

- Mỗi vai có vùng ghi riêng (`scope` trong `.claude/agents/<vai>.md`). Hook `scope_guard.py` chặn ghi ngoài vùng.
- Hook chung (file nhạy cảm, đường dẫn ngoài dự án, lệnh phá huỷ, cấu hình agent) không ai nới được, kể cả người dùng qua đội.
- Bị chặn ghi: hệ thống báo `coordinator`. Coordinator chỉ ĐỀ XUẤT quyền ghi tối thiểu bằng `grant_access`. Leader được duyệt như người dùng nhưng phải hỏi người dùng và nhận được trả lời trước (hệ thống kiểm tra); người dùng cũng có thể bấm Đồng ý/Từ chối trên giao diện.
- Quyền được cấp hết khi sang lần chạy mới; xem và gỡ ở "Cài đặt đội".
- Bật/tắt skill và công cụ web từng vai ở "Cài đặt đội" (hook `monitor/guard.py` thi hành).
