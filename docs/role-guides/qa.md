# QA / Tester (`cc-qa`)

Vai trò QA/Tester: viết test, tái hiện lỗi, kịch bản e2e. Chỉ được sửa file test.

## Mở session

```bash
.claude/bin/cc-qa        # sau khi leader chạy `setup project --roles qa`
```

Hoặc trong Claude Code: `/plugin marketplace add <org>/guardrails-crew` rồi `/plugin install role-qa@guardrails-crew`.
Session chạy tự động: `.claude/bin/cc-auto qa` (cần managed settings, xem README).

## Vùng được ghi (scope)

- `tests/**`
- `e2e/**`
- `**/*.test.*`
- `**/*.spec.*`
- `**/test_*.py`
- `**/*_test.py`
- `**/__tests__/**`
- `**/conftest.py`
- `QUESTIONS.md`, `TASKS.md` (hàng đợi câu hỏi và việc cần làm)

Mọi thứ ngoài scope chỉ được đọc hoặc bị cấm hẳn. Cần sửa chỗ khác thì ghi câu hỏi vào `QUESTIONS.md`.

## Vùng cấm đọc thêm

- (chỉ các vùng cấm chung: .env, secrets, khoá, chứng chỉ, trạng thái hạ tầng)

## Lệnh Bash được phép sẵn

- `pytest:*`
- `python3 -m pytest:*`
- `npx vitest:*`
- `npx playwright test:*`
- `npm run test:*`
- `npm test:*`

Lệnh bị cấm riêng của role nằm trong `plugins/role-qa/scope.json` (`deny_commands`); lớp chung còn cấm xoá đệ quy, force push, reset cứng, commit bỏ qua kiểm tra, tải và chạy script lạ, in toàn bộ biến môi trường, merge PR.

## Hook

- `qa-scope-guard`
- `run-related-test`
- `stop-if-tests-red`

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn. Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm.

## Skill

- `/role-qa:write-tests`: Viết test cho code hiện có: trường hợp thường, biên và lỗi. Dùng khi cần bổ sung độ phủ cho một module.
- `/role-qa:repro-bug`: Tái hiện lỗi bằng một test thất bại trước khi báo lỗi. Dùng khi nhận báo cáo lỗi cần bằng chứng.
- `/role-qa:e2e-scenario`: Dựng kịch bản kiểm thử end-to-end từ user story. Dùng khi có story mới cần kiểm thử luồng đầy đủ.

Skill ngữ cảnh công ty:
- `test-strategy` (khung rỗng, leader điền)
- `test-data-rules` (khung rỗng, leader điền)

## Subagent

- `test-writer`: Viết và chạy test, chỉ trong phạm vi file test; không đụng code chính. Công cụ: Read, Grep, Glob, Edit, Write, Bash.

## Kiểm tra trước khi giao cho team

1. Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy đủ hook chung và hook của role.
2. Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài scope: cả ba phải bị chặn.
3. Làm một việc đúng scope: phải chạy trơn, hook sau khi sửa có chạy.
