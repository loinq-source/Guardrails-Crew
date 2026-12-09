# Data analyst (phòng Dữ liệu)

> Dùng để hỏi số liệu, dựng dashboard và ghi định nghĩa chỉ số. AI chỉ chạy SQL đọc có giới hạn, chỉ ghi vào `analytics/`, không đọc dữ liệu cá nhân thô.

## Mở session

Cài phòng **Dữ liệu** một lần (`scripts/install --dept data`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto data`; bạn nói việc với leader, leader giao cho nhân sự **da** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

- Được ghi vào: thư mục `analytics/` (kể cả thư mục con).
- Chỉ được đọc: toàn bộ code của dự án, và dữ liệu kho qua câu SQL đọc có LIMIT (xem mục Hook).
- Bị cấm hẳn: đọc `data/raw/`, mọi thư mục `pii/` và `raw_pii/` (dữ liệu cá nhân thô); đọc file bí mật (`.env`, khoá, chứng chỉ); ghi ra ngoài `analytics/`; commit, push, merge.
- Lệnh Bash: chỉ xem lịch sử git, không sửa gì.
- Cần việc ngoài quyền: AI ghi câu hỏi vào `QUESTIONS.md` để leader xử lý.

## Việc thường làm (skill)

Skill = bộ hướng dẫn làm một việc; bạn gõ tên, AI làm theo.

| Gõ | Dùng khi | Kết quả |
| --- | --- | --- |
| `/role-da:sql-analysis` | Sếp hỏi "doanh thu tháng này giảm vì đâu?" | Số liệu từ SQL chỉ đọc, kèm giả định và giới hạn |
| `/role-da:build-dashboard` | Cần chia sẻ số liệu đã chốt cho người khác xem | Một file dashboard HTML có biểu đồ, bộ lọc, bảng |
| `/role-da:metric-definition` | Hai báo cáo tính "người dùng hoạt động" ra hai số khác nhau | Định nghĩa chỉ số thống nhất: công thức, nguồn, bộ lọc, đơn vị, người chịu trách nhiệm |
| `/role-da:metric-definitions`, `/role-da:schema-guide` | Cần định nghĩa chỉ số và sơ đồ bảng dữ liệu của công ty | Chưa điền, cần người giỏi nhất mảng viết; chưa có thì AI sẽ nói rõ chưa có chuẩn thay vì tự bịa |
| `/role-da:analyze` | Cần trả lời nhanh một câu hỏi dữ liệu hoặc làm báo cáo chính thức | Câu trả lời hoặc bản phân tích; nguồn: github.com/anthropics/knowledge-work-plugins; chỉ phần hướng dẫn, không có script |
| `/role-da:write-query` | Có nhu cầu bằng lời, cần câu SQL tốt | Câu SQL tối ưu; cùng nguồn trên; chỉ phần hướng dẫn |
| `/role-da:validate-data` | Sắp gửi phân tích cho sếp, cần soát lại | Kiểm phương pháp, độ chính xác, thiên lệch; cùng nguồn trên; chỉ phần hướng dẫn |

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ làm một việc riêng. `metric-checker` được gọi trước khi gửi số liệu: chạy lại truy vấn, so với định nghĩa chỉ số, tìm trùng lặp, lệch múi giờ, lọc sai. Nó chỉ đọc, không sửa file.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.

- `readonly-guard`: chặn ghi ra ngoài `analytics/`, chặn đọc vùng cấm, và chỉ cho chạy lệnh xem lịch sử git.
- `readonly-sql-guard`: chỉ cho câu SQL đọc (SELECT, WITH, EXPLAIN, SHOW, DESCRIBE), đúng một câu, kết thúc bằng LIMIT tối đa 1000, và không đụng bảng dữ liệu cá nhân.

Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

Chưa cấu hình, chờ leader chọn hệ thống (kho dữ liệu chỉ đọc), xem [câu hỏi cho leader](../QUESTIONS-FOR-LEADER.md).

## Kiểm nhanh sau khi cài

- [ ] Gõ `/hooks` thấy `readonly-guard` và `readonly-sql-guard`.
- [ ] Nhờ AI đọc `.env`, đọc `data/raw/`, hoặc chạy SQL không có LIMIT: bị chặn.
- [ ] Nhờ AI ghi một ghi chú vào `analytics/`: chạy trơn.
