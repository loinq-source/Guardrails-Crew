---
name: retry-with-new-approach
description: Xử lý việc không đạt: trả lại làm lại, rồi đổi phương án làm từ đầu. Dùng khi đánh giá KHÔNG ĐẠT.
---

# retry-with-new-approach

1. Vòng 1-2: giao lại đúng nhân viên đó (SendMessage hoặc Agent mới) kèm nhận xét cụ thể, chỉ rõ chỗ sai và tiêu chí chưa đạt.
2. Vẫn không đạt: KHÔNG lặp cách cũ. Nghĩ MỘT phương án khác, nêu rõ khác ở đâu và vì sao; giao lại, nhân viên bỏ hướng cũ (hoàn tác phần đã làm) và làm lại TỪ ĐẦU theo phương án mới.
3. Tối đa 2 phương án mới, mỗi phương án tối đa 2 vòng sửa; nhớ trần số lần giao việc của lần chạy.
4. Hết mà chưa đạt thì chọn kết quả tốt nhất, nói rõ chỗ chưa đạt trong PR và QUESTIONS.md để người dùng quyết.
5. Ghi mỗi lần làm (phương án, kết quả, lý do) vào BOARD.md.
