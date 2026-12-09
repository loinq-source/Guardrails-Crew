---
name: open-pull-request
description: Tích hợp các nhánh đã đạt và mở Pull Request cho người dùng duyệt. Dùng khi mọi việc đã được đánh giá.
---

# open-pull-request

1. Chạy `crew-dispatch pending`: phải không còn nhánh nào chờ đánh giá.
2. Tạo nhánh `agent/<mã-phòng>-<ngày-giờ>` từ nhánh hiện tại, `git merge --no-ff` từng nhánh ĐẠT; xung đột thì `git merge --abort` và giao lại nhân viên rebase.
3. Push nhánh agent và `gh pr create` với mô tả: task, ai làm gì, kết quả kiểm, các đề xuất tối ưu chưa làm, rủi ro còn lại.
4. KHÔNG merge PR, KHÔNG push main. Báo người dùng link PR rồi dừng.
