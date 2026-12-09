# Security (phòng Kỹ thuật)

> Role bảo mật: AI quét, rà soát và chỉ ghi báo cáo vào `reports/security/`; không sửa code, không commit, không push.

## Mở session

Cài phòng **Kỹ thuật** một lần (`scripts/install --dept dev`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto dev`; bạn nói việc với leader, leader giao cho nhân sự **security** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

| Loại | Nội dung |
|---|---|
| Được ghi vào | `reports/security/**`, `QUESTIONS.md`, `TASKS.md` |
| Chỉ được đọc | Toàn bộ code và mọi thứ còn lại |
| Bị cấm hẳn (mọi role) | `.env`, secret, khoá, chứng chỉ, trạng thái hạ tầng |

Lệnh Bash được phép sẵn:
- `semgrep`: quét code tìm lỗ hổng.
- `gitleaks`: tìm secret bị lộ trong code và lịch sử git.
- `pip-audit`, `npm audit`: kiểm tra lỗ hổng thư viện Python và Node.
- `trivy`: quét container image và thư viện.
- `git status`, `git diff`, `git log`: chỉ xem.

Bị cấm riêng: `git commit`, `git push`. Cần sửa code thì ghi câu hỏi vào `QUESTIONS.md`.

## Việc thường làm (skill)

Skill = bài hướng dẫn sẵn mà bạn gọi bằng lệnh `/`.

| Gõ | Dùng khi | Kết quả |
|---|---|---|
| `/role-security:threat-model` | Có tính năng thanh toán mới | Phân tích mối đe doạ từng thành phần (STRIDE), ghi thành báo cáo |
| `/role-security:audit-deps` | Trước khi phát hành | Danh sách lỗ hổng thư viện Python, Node và image |
| `/role-security:secret-sweep` | Nghi ai đó lỡ commit khoá | Quét secret toàn bộ lịch sử git bằng Gitleaks |
| `security-policy`, `threat-model-template` | Công ty có chuẩn riêng | Chưa điền, cần leader hoặc người giỏi nhất mảng viết |

Skill cộng đồng (chép từ `trailofbits/skills`, chỉ phần hướng dẫn, không có script):
- `/role-security:semgrep`: quét tĩnh bằng Semgrep.
- `/role-security:codeql`: quét tĩnh bằng CodeQL.
- `/role-security:sarif-parsing`: đọc kết quả quét định dạng SARIF.
- `/role-security:differential-review`: rà bảo mật các thay đổi code.
- `/role-security:sharp-edges`: tìm API và cấu hình dễ gây lỗi bảo mật.

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ chạy riêng một việc. `security-reviewer` chỉ đọc code, chạy Semgrep và Gitleaks, báo cáo theo mức độ, vị trí, vấn đề, cách sửa.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.
- `readonly-guard`: chỉ cho ghi trong `reports/security/`, chặn mọi chỗ khác và lệnh bị cấm.

Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm. Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

MCP = cổng cho AI nối với dịch vụ ngoài.
- `github-code-security`: đọc cảnh báo bảo mật code, Dependabot và secret trên GitHub, chỉ đọc (cần biến `GITHUB_MCP_TOKEN`).

## Kiểm nhanh sau khi cài

- [ ] Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy hook chung và hook của role.
- [ ] Nhờ AI đọc `.env`, sửa file code, chạy `git commit`: cả ba phải bị chặn.
- [ ] Chạy `/role-security:audit-deps`: báo cáo ghi được vào `reports/security/`.

Về [README](../../README.md).
