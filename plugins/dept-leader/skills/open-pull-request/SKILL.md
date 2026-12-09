---
name: open-pull-request
description: Chốt nhánh và mở Pull Request cho người dùng duyệt. Dùng khi mọi việc đã được đánh giá.
---

# open-pull-request

1. Chạy `crew-dispatch pending`: phải không còn việc nào chờ đánh giá.
2. Nhân viên làm trong cùng worktree của bạn nên không cần merge: `git switch -c agent/<mã-phòng>-<ngày-giờ>`, rồi `git add -A` và `git commit` (nhân viên đã commit phần của họ thì chỉ commit phần còn lại).
3. Push nhánh agent và `gh pr create` với mô tả: task, ai làm gì, kết quả kiểm, các đề xuất tối ưu chưa làm, rủi ro còn lại.
4. KHÔNG merge PR, KHÔNG push main. Báo người dùng link PR rồi dừng.
