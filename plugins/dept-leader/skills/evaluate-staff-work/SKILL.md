---
name: evaluate-staff-work
description: Đánh giá kết quả nhân viên bàn giao và chốt đề xuất tối ưu. BẮT BUỘC cho mỗi nhánh nhân viên trước khi merge hoặc mở PR.
---

# evaluate-staff-work

1. Chạy `crew-dispatch pending` để biết nhánh nào chờ đánh giá; đọc báo cáo bàn giao của nhân viên và đề xuất tối ưu của họ.
2. Xem thay đổi bằng `git diff <nhánh gốc>...<nhánh nhân viên>`; đối chiếu từng TIÊU CHÍ XONG đã giao; kiểm test/kết quả kiểm mà nhân viên nêu.
3. Kết luận ĐẠT hoặc KHÔNG ĐẠT kèm lý do cụ thể, rồi nêu đề xuất tối ưu: cách làm tốt hơn, rủi ro, việc nên làm tiếp (hoặc nói rõ vì sao không có).
4. Ghi bằng `crew-dispatch review <nhánh> <dat|khong-dat> "<lý do + đề xuất tối ưu>"`. Chưa ghi hết thì không merge, không mở PR, không dừng được.
5. Đề xuất đáng làm thì giao lại nhân viên (việc mới); phần còn lại ghi vào mô tả PR cho người dùng.
