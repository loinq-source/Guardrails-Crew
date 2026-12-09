---
name: assign-work
description: Chia task của người dùng thành các việc nhỏ và giao cho đúng nhân viên kèm tiêu chí xong. Dùng khi vừa nhận task mới.
---

# assign-work

1. Làm rõ task: mục tiêu, phạm vi, ràng buộc. Chỗ nào chưa rõ thì hỏi người dùng trước khi giao.
2. Tách thành các việc theo chuyên môn; mỗi việc một người làm, một nhánh riêng; việc phụ thuộc nhau thì xếp thứ tự.
3. Với mỗi việc viết: bối cảnh, file/khu vực liên quan, TIÊU CHÍ XONG đo được, điều KHÔNG làm. Giao bằng `crew-dispatch run <vai-trò> "<việc>"`.
4. Việc cần nhiều vai trò phối hợp thì nói rõ ai hỏi ai bằng `crew-dispatch consult`; việc của phòng khác chỉ nhờ trưởng phòng đó bằng `crew-dispatch ask`.
5. Ghi bảng việc, người làm, trạng thái, phương án vào BOARD.md.
