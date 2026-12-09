# DevOps (phòng Kỹ thuật)

> Role pipeline và hạ tầng: AI sửa workflow, Dockerfile, `infra/` và xem trước thay đổi, nhưng không được áp dụng lên hạ tầng thật hay thao tác prod.

## Mở session

Cài phòng **Kỹ thuật** một lần (`scripts/install --dept dev`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto dev`; bạn nói việc với leader, leader giao cho nhân sự **devops** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

| Loại | Nội dung |
|---|---|
| Được ghi vào | `.github/**`, `infra/**`, `**/Dockerfile*`, `QUESTIONS.md`, `TASKS.md` |
| Chỉ được đọc | Mọi thứ còn lại trong dự án |
| Bị cấm đọc | `*.tfvars`, `*.tfvars.json`, `infra/**/secrets/**` |
| Bị cấm hẳn (mọi role) | `.env`, secret, khoá, chứng chỉ, trạng thái hạ tầng |

Lệnh Bash được phép sẵn:
- `actionlint`, `zizmor`: soi lỗi và lỗ hổng trong workflow GitHub Actions.
- `terraform plan/validate/fmt`, `tofu plan`: xem trước, kiểm tra, format (không áp dụng).
- `kubectl get/describe/diff`: chỉ xem trạng thái cụm Kubernetes.
- `helm template`, `helm lint`: dựng và kiểm tra chart ở máy local.
- `docker build`, `trivy image`, `hadolint`: build image, quét lỗ hổng image, lint Dockerfile.
- `git status`, `git diff`, `git log`: chỉ xem.

Bị cấm riêng: `terraform/tofu apply/destroy/import/state rm|mv`, `pulumi up/destroy`, `kubectl delete`, `helm uninstall/delete`, xuất bản gói (`npm publish`...). Cần sửa ngoài vùng ghi thì ghi câu hỏi vào `QUESTIONS.md`.

## Việc thường làm (skill)

Skill = bài hướng dẫn sẵn mà bạn gọi bằng lệnh `/`.

| Gõ | Dùng khi | Kết quả |
|---|---|---|
| `/role-devops:bump-action` | Cần nâng `actions/checkout` lên bản mới | Action khoá theo commit SHA, có ghi chú version |
| `/role-devops:dockerfile-review` | Sửa hoặc thêm Dockerfile | Rà base image, user không phải root, layer cache, không lộ secret |
| `/role-devops:incident-runbook` | Dịch vụ lỗi lúc 2 giờ sáng | Log, timeline và các bước xử lý (chỉ đọc, không thao tác prod) |
| `action-pinning-policy`, `deploy-process` | Công ty có chuẩn riêng | Chưa điền, cần leader hoặc người giỏi nhất mảng viết |

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ chạy riêng một việc. `infra-reviewer` chỉ đọc, chạy lệnh xem trước (như `terraform plan`) và quét image, không áp dụng gì.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.
- `scope-guard`: chặn ghi ngoài vùng của role và chặn lệnh bị cấm.
- `require-sha-pin`: chặn sửa workflow nếu có action chưa khoá theo commit SHA.
- `block-prod-cmd`: chặn mọi lệnh triển khai hoặc xoá trên môi trường prod.
- `workflow-lint`: sau khi sửa workflow, tự chạy `actionlint` và `zizmor`.

Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm. Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

MCP = cổng cho AI nối với dịch vụ ngoài.
- `github`: đọc GitHub ở chế độ chỉ đọc (cần biến `GITHUB_MCP_TOKEN`).

## Kiểm nhanh sau khi cài

- [ ] Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy hook chung và hook của role.
- [ ] Nhờ AI đọc `.tfvars`, chạy `terraform apply`, thêm action không khoá SHA vào workflow: cả ba phải bị chặn.
- [ ] Sửa một workflow đúng cách: `actionlint` và `zizmor` tự chạy.

Về [README](../../README.md).
