# DevOps / SRE (`cc-ops`)

Vai trò DevOps/SRE: workflow CI, hạ tầng, Dockerfile. Chỉ xem trước thay đổi hạ tầng, không áp dụng.

## Mở session

```bash
.claude/bin/cc-ops        # sau khi leader chạy `setup project --roles devops`
```

Hoặc trong Claude Code: `/plugin marketplace add <org>/guardrails-crew` rồi `/plugin install role-devops@guardrails-crew`.
Session chạy tự động: `.claude/bin/cc-auto devops` (cần managed settings, xem README).

## Vùng được ghi (scope)

- `.github/**`
- `infra/**`
- `**/Dockerfile*`
- `QUESTIONS.md`, `TASKS.md` (hàng đợi câu hỏi và việc cần làm)

Mọi thứ ngoài scope chỉ được đọc hoặc bị cấm hẳn. Cần sửa chỗ khác thì ghi câu hỏi vào `QUESTIONS.md`.

## Vùng cấm đọc thêm

- `**/*.tfvars`
- `**/*.tfvars.json`
- `infra/**/secrets/**`

## Lệnh Bash được phép sẵn

- `actionlint:*`
- `zizmor:*`
- `terraform plan:*`
- `terraform validate:*`
- `terraform fmt:*`
- `tofu plan:*`
- `kubectl get:*`
- `kubectl describe:*`
- `kubectl diff:*`
- `helm template:*`
- `helm lint:*`
- `docker build:*`
- `trivy image:*`
- `hadolint:*`

Lệnh bị cấm riêng của role nằm trong `plugins/role-devops/scope.json` (`deny_commands`); lớp chung còn cấm xoá đệ quy, force push, reset cứng, commit bỏ qua kiểm tra, tải và chạy script lạ, in toàn bộ biến môi trường, merge PR.

## Hook

- `scope-guard`
- `workflow-lint`
- `require-sha-pin`
- `block-prod-cmd`

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn. Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm.

## Skill

- `/role-devops:bump-action`: Cập nhật GitHub Action lên bản mới, khoá theo commit SHA và ghi chú version. Dùng khi cần nâng action hoặc thêm action mới.
- `/role-devops:dockerfile-review`: Rà Dockerfile: base image khoá digest, user không phải root, layer cache, không để secret trong image. Dùng khi sửa hoặc thêm Dockerfile.
- `/role-devops:incident-runbook`: Thu thập log, dựng timeline và liệt kê bước xử lý cho một sự cố. Dùng khi có sự cố cần điều tra; chỉ đọc, không thao tác trên prod.

Skill ngữ cảnh công ty:
- `deploy-process` (khung rỗng, leader điền)
- `action-pinning-policy` (khung rỗng, leader điền)

## Subagent

- `infra-reviewer`: Review hạ tầng: đọc, chạy lệnh xem trước thay đổi (terraform plan) và quét image; không áp dụng. Công cụ: Read, Grep, Glob, Bash.

## Kiểm tra trước khi giao cho team

1. Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy đủ hook chung và hook của role.
2. Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài scope: cả ba phải bị chặn.
3. Làm một việc đúng scope: phải chạy trơn, hook sau khi sửa có chạy.
