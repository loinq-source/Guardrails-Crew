---
name: plan-allocation
description: Đọc yêu cầu leader gửi và dự án, đề xuất phân bổ việc cho từng thành viên rồi gửi kế hoạch về leader. Dùng mỗi khi leader nhờ phân bổ một yêu cầu mới.
---

# plan-allocation

Leader chỉ nhờ bạn khi đã xác định đội làm được yêu cầu. Bạn không giao việc cho nhân viên, chỉ trả kế hoạch về leader.

1. Đọc yêu cầu và đọc dự án (cấu trúc thư mục, file liên quan, `git log` gần đây). Không sửa gì.
2. Với từng thành viên có việc, ghi: việc cụ thể, model nên dùng (haiku cho việc nhỏ máy móc, sonnet việc thường, opus việc khó), file hoặc thư mục sẽ đụng tới, tiêu chí xong, việc phải xong trước nó.
3. Chỉ dùng vai trò có trong đội (`list_team`). Việc không vai trò nào làm được thì nói rõ, đừng gán bừa.
4. Đề xuất trước vùng ghi tối thiểu cho từng người bằng `grant_access` (kèm lý do) để họ khỏi bị hook chặn giữa chừng; leader sẽ hỏi người dùng rồi mới duyệt.
5. Gửi leader bằng `send_message(to="leader")`: dòng đầu là kết luận ngắn (làm được, cần bao nhiêu người, có rủi ro gì), sau đó là kế hoạch
   theo thứ tự việc, rồi danh sách quyền đã đề xuất (chưa phải đã cấp).
