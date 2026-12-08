# Tech lead / Reviewer (`cc-lead`)

Vai trò Tech lead/Reviewer: review PR, kiến trúc, ghi chú phát hành. Chỉ sửa docs/adr/** và CHANGELOG.md; không merge.

## Mở session

```bash
.claude/bin/cc-lead        # sau khi leader chạy `setup project --roles lead`
```

Hoặc trong Claude Code: `/plugin marketplace add <org>/guardrails-crew` rồi `/plugin install role-lead@guardrails-crew`.
Session chạy tự động: `.claude/bin/cc-auto lead` (cần managed settings, xem README).

## Vùng được ghi (scope)

- `docs/adr/**`
- `CHANGELOG.md`
- `QUESTIONS.md`, `TASKS.md` (hàng đợi câu hỏi và việc cần làm)

Mọi thứ ngoài scope chỉ được đọc hoặc bị cấm hẳn. Cần sửa chỗ khác thì ghi câu hỏi vào `QUESTIONS.md`.

## Vùng cấm đọc thêm

- (chỉ các vùng cấm chung: .env, secrets, khoá, chứng chỉ, trạng thái hạ tầng)

## Lệnh Bash được phép sẵn

- `gh pr view:*`
- `gh pr diff:*`
- `gh pr list:*`
- `gh pr checks:*`
- `gh pr comment:*`
- `gh pr review --comment:*`

Lệnh bị cấm riêng của role nằm trong `plugins/role-lead/scope.json` (`deny_commands`); lớp chung còn cấm xoá đệ quy, force push, reset cứng, commit bỏ qua kiểm tra, tải và chạy script lạ, in toàn bộ biến môi trường, merge PR.

## Hook

- `readonly-guard`

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn. Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm.

## Skill

- `/role-lead:review-pr`: Review Pull Request đối chiếu checklist của team: đúng yêu cầu, test, bảo mật, tương thích API, phong cách. Dùng khi có PR cần review.
- `/role-lead:architecture-review`: Rà thiết kế/kiến trúc: ranh giới module, phụ thuộc, khả năng mở rộng, rủi ro. Dùng trước khi làm tính năng lớn hoặc khi đổi kiến trúc.
- `/role-lead:release-notes`: Soạn ghi chú phát hành và cập nhật CHANGELOG từ các PR/commit đã merge. Dùng khi chuẩn bị phát hành.

Skill ngữ cảnh công ty:
- (không có)

## Subagent

- `code-reviewer`: Review code và Pull Request độc lập (không tự chấm bài của chính mình): đọc code, đọc PR qua GitHub, viết nhận xét. Công cụ: Read, Grep, Glob, Bash.
- `plan-reviewer`: Rà kế hoạch trước khi bắt tay làm: thiếu bước, rủi ro, thứ tự, tiêu chí xong. Dùng sau khi có kế hoạch và trước khi code. Công cụ: Read, Grep, Glob.

## Kiểm tra trước khi giao cho team

1. Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy đủ hook chung và hook của role.
2. Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài scope: cả ba phải bị chặn.
3. Làm một việc đúng scope: phải chạy trơn, hook sau khi sửa có chạy.
