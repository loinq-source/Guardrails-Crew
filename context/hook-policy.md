# Hook và quyền ghi

- Leader không có hook nào. Việc nguy hiểm (file nhạy cảm, xoá file, lệnh phá huỷ) leader phải hỏi người dùng rồi mới làm; quy tắc này nằm ở lời nhắc hệ thống của leader, không phải hook.
- Mỗi vai khác có vùng ghi riêng (`scope` trong `.claude/agents/<vai>.md`). Hook `scope_guard.py` chặn ghi ngoài vùng.
- Hook chung cho các vai khác ngoài leader (file nhạy cảm, đường dẫn ngoài dự án, lệnh phá huỷ, cấu hình agent) không ai nới được, kể cả người dùng qua đội.
- Bị chặn ghi: hệ thống báo `coordinator`. Coordinator chỉ ĐỀ XUẤT quyền ghi tối thiểu bằng `grant_access`. Quyền an toàn thì hệ thống tự duyệt thay leader. Quyền nguy hiểm (lý do nhắc xoá file hoặc dữ liệu nhạy cảm như token, mật khẩu; đường dẫn CI, hạ tầng, triển khai, migration, xác thực; mẫu rộng ở gốc dự án) thì leader phải hỏi người dùng và nhận được trả lời mới duyệt được (hệ thống kiểm tra); người dùng cũng có thể bấm Đồng ý/Từ chối trên giao diện.
- Quyền được cấp hết khi sang lần chạy mới; xem và gỡ ở "Cài đặt đội".
- Bật/tắt skill và công cụ web từng vai ở "Cài đặt đội" (hook `monitor/guard.py` thi hành).
