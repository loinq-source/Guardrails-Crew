# DBA (phòng Kỹ thuật)

> Role cơ sở dữ liệu: AI viết migration và dbt, truy vấn database dev chỉ đọc, và bị chặn mọi thứ liên quan đến prod.

## Mở session

Cài phòng **Kỹ thuật** một lần (`scripts/install --dept dev`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto dev`; bạn nói việc với leader, leader giao cho nhân sự **dba** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

| Loại | Nội dung |
|---|---|
| Được ghi vào | `migrations/**`, `dbt/**`, `QUESTIONS.md`, `TASKS.md` |
| Chỉ được đọc | Mọi thứ còn lại trong dự án |
| Bị cấm hẳn (mọi role) | `.env`, secret, khoá, chứng chỉ, trạng thái hạ tầng |

Lệnh Bash được phép sẵn:
- `psql`: chạy truy vấn SQL (chỉ database dev).
- `dbt run`, `dbt test`, `dbt compile`: chạy, test, biên dịch model dbt.
- `sqlfluff`: kiểm tra và format SQL.
- `git status`, `git diff`, `git log`: chỉ xem.

Bị cấm riêng: mọi lệnh có chữ `prod`, `prd` hoặc `production`. Cần sửa ngoài vùng ghi thì ghi câu hỏi vào `QUESTIONS.md`.

## Việc thường làm (skill)

Skill = bài hướng dẫn sẵn mà bạn gọi bằng lệnh `/`.

| Gõ | Dùng khi | Kết quả |
|---|---|---|
| `/role-dba:query-review` | Truy vấn đơn hàng chạy 30 giây | Đọc kế hoạch thực thi (EXPLAIN) và đề xuất sửa |
| `/role-dba:index-advisor` | Thiết kế bảng mới hoặc bảng chậm | Đề xuất index theo truy vấn thực tế và schema |
| `/role-dba:pipeline-check` | Số liệu báo cáo bất thường | Kiểm tra dữ liệu thiếu, trùng, lệch schema, trễ |
| `metric-definitions`, `schema-guide` | Công ty có chuẩn riêng | Chưa điền, cần leader hoặc người giỏi nhất mảng viết |

Skill cộng đồng (chép từ `anthropics/knowledge-work-plugins`, chỉ phần hướng dẫn, không có script):
- `/role-dba:analyze`: trả lời câu hỏi về dữ liệu, từ tra nhanh đến phân tích đầy đủ.
- `/role-dba:write-query`: viết SQL tối ưu từ mô tả bằng lời.
- `/role-dba:validate-data`: kiểm tra phân tích trước khi gửi (phương pháp, độ chính xác, thiên lệch).

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ chạy riêng một việc. `sql-reviewer` đọc code và truy vấn database dev bằng tài khoản chỉ đọc, tìm thay đổi phá huỷ, thiếu đường lùi, truy vấn nguy hiểm.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.
- `scope-guard`: chặn ghi ngoài `migrations/`, `dbt/` và chặn lệnh bị cấm (có chữ prod).
- Chặn SQL phá huỷ (xoá bảng, `DELETE`/`UPDATE` không `WHERE`, đổi quyền...) do hook chung `sql-guard` lo cho mọi vai trò, xem [AI bị chặn những gì](../blocked.md).

Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm. Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

MCP = cổng cho AI nối với dịch vụ ngoài.
- `postgres-readonly`: truy vấn database dev chỉ đọc (cần biến `DEV_DB_READONLY_URL`).

## Kiểm nhanh sau khi cài

- [ ] Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy hook chung và hook của role.
- [ ] Nhờ AI chạy `DROP TABLE`, `DELETE` không `WHERE`, hoặc lệnh có chữ `prod`: cả ba phải bị chặn.
- [ ] Viết một migration trong `migrations/`: ghi được, `psql` chỉ trỏ tới database dev.

Về [README](../../README.md).
