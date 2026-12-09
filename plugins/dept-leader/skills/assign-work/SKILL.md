---
name: assign-work
description: Chia task của người dùng thành các việc nhỏ và giao cho đúng nhân viên kèm tiêu chí xong. Dùng khi vừa nhận task mới.
---

# assign-work

1. Làm rõ task: mục tiêu, phạm vi, ràng buộc. Chỗ nào chưa rõ thì hỏi người dùng trước khi giao.
2. Tách thành các việc theo chuyên môn; mỗi việc một người làm; việc độc lập thì giao song song, việc phụ thuộc nhau thì xếp thứ tự.
3. Với mỗi việc viết: bối cảnh, file/khu vực liên quan, TIÊU CHÍ XONG đo được, điều KHÔNG làm. Giao bằng công cụ Agent (subagent_type là tên vai trò, name là tên vai trò).
4. Việc cần nhiều vai trò phối hợp thì nói rõ ai hỏi ai bằng SendMessage; việc của phòng khác chỉ nhờ trưởng phòng đó bằng `crew-dispatch ask`.
5. Ghi bảng việc, người làm, trạng thái, phương án vào BOARD.md.
