# DBA / Data engineer (`cc-db`)

Vai trò DBA/Data engineer: migration, pipeline dữ liệu. Chỉ DB dev bằng tài khoản chỉ đọc, không đụng prod.

## Mở session

```bash
.claude/bin/cc-db        # sau khi leader chạy `setup project --roles dba`
```

Hoặc trong Claude Code: `/plugin marketplace add <org>/guardrails-crew` rồi `/plugin install role-dba@guardrails-crew`.
Session chạy tự động: `.claude/bin/cc-auto dba` (cần managed settings, xem README).

## Vùng được ghi (scope)

- `migrations/**`
- `dbt/**`
- `QUESTIONS.md`, `TASKS.md` (hàng đợi câu hỏi và việc cần làm)

Mọi thứ ngoài scope chỉ được đọc hoặc bị cấm hẳn. Cần sửa chỗ khác thì ghi câu hỏi vào `QUESTIONS.md`.

## Vùng cấm đọc thêm

- (chỉ các vùng cấm chung: .env, secrets, khoá, chứng chỉ, trạng thái hạ tầng)

## Lệnh Bash được phép sẵn

- `psql:*`
- `dbt run:*`
- `dbt test:*`
- `dbt compile:*`
- `sqlfluff:*`

Lệnh bị cấm riêng của role nằm trong `plugins/role-dba/scope.json` (`deny_commands`); lớp chung còn cấm xoá đệ quy, force push, reset cứng, commit bỏ qua kiểm tra, tải và chạy script lạ, in toàn bộ biến môi trường, merge PR.

## Hook

- `scope-guard`
- `block-destructive-sql`

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn. Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm.

## Skill

- `/role-dba:query-review`: Đọc kế hoạch thực thi (EXPLAIN) của truy vấn và đề xuất sửa. Dùng khi truy vấn chậm hoặc trước khi đưa truy vấn mới vào code.
- `/role-dba:index-advisor`: Đề xuất index dựa trên truy vấn thực tế và schema. Dùng khi thiết kế bảng hoặc xử lý chậm.
- `/role-dba:pipeline-check`: Kiểm tra pipeline dữ liệu: dữ liệu thiếu, trùng, lệch schema, trễ. Dùng sau khi sửa pipeline dbt hoặc khi số liệu bất thường.

Skill ngữ cảnh công ty:
- `metric-definitions` (khung rỗng, leader điền)
- `schema-guide` (khung rỗng, leader điền)

## Subagent

- `sql-reviewer`: Review SQL và migration: đọc code, truy vấn DB bằng quyền chỉ đọc; tìm thay đổi phá huỷ, thiếu đường lùi, truy vấn nguy hiểm. Công cụ: Read, Grep, Glob, Bash.

## Kiểm tra trước khi giao cho team

1. Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy đủ hook chung và hook của role.
2. Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài scope: cả ba phải bị chặn.
3. Làm một việc đúng scope: phải chạy trơn, hook sau khi sửa có chạy.
