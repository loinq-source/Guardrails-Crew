# Security (`cc-sec`)

Vai trò Security: rà soát, quét lỗ hổng. Không sửa code; chỉ ghi báo cáo vào reports/security/**.

## Mở session

```bash
.claude/bin/cc-sec        # sau khi leader chạy `setup project --roles security`
```

Hoặc trong Claude Code: `/plugin marketplace add <org>/guardrails-crew` rồi `/plugin install role-security@guardrails-crew`.
Session chạy tự động: `.claude/bin/cc-auto security` (cần managed settings, xem README).

## Vùng được ghi (scope)

- `reports/security/**`
- `QUESTIONS.md`, `TASKS.md` (hàng đợi câu hỏi và việc cần làm)

Mọi thứ ngoài scope chỉ được đọc hoặc bị cấm hẳn. Cần sửa chỗ khác thì ghi câu hỏi vào `QUESTIONS.md`.

## Vùng cấm đọc thêm

- (chỉ các vùng cấm chung: .env, secrets, khoá, chứng chỉ, trạng thái hạ tầng)

## Lệnh Bash được phép sẵn

- `semgrep:*`
- `gitleaks:*`
- `pip-audit:*`
- `npm audit:*`
- `trivy:*`

Lệnh bị cấm riêng của role nằm trong `plugins/role-security/scope.json` (`deny_commands`); lớp chung còn cấm xoá đệ quy, force push, reset cứng, commit bỏ qua kiểm tra, tải và chạy script lạ, in toàn bộ biến môi trường, merge PR.

## Hook

- `readonly-guard`

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn. Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm.

## Skill

- `/role-security:threat-model`: Phân tích mối đe doạ theo từng thành phần (STRIDE) và ghi báo cáo. Dùng khi có tính năng hoặc kiến trúc mới.
- `/role-security:audit-deps`: Quét lỗ hổng thư viện Python, Node và container image. Dùng định kỳ hoặc trước khi phát hành.
- `/role-security:secret-sweep`: Quét secret trong toàn bộ lịch sử git bằng Gitleaks. Dùng khi nghi lộ secret hoặc trước khi mở mã nguồn.

Skill ngữ cảnh công ty:
- `security-policy` (khung rỗng, leader điền)
- `threat-model-template` (khung rỗng, leader điền)

## Subagent

- `security-reviewer`: Review bảo mật: đọc code, chạy Semgrep và Gitleaks; báo cáo theo mức độ, vị trí, vấn đề, cách sửa. Công cụ: Read, Grep, Glob, Bash.

## Kiểm tra trước khi giao cho team

1. Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy đủ hook chung và hook của role.
2. Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài scope: cả ba phải bị chặn.
3. Làm một việc đúng scope: phải chạy trơn, hook sau khi sửa có chạy.
