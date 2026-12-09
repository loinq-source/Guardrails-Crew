# QA (phòng Kỹ thuật)

> Role kiểm thử: AI chỉ được ghi file test, không sửa code chính và không đẩy code lên remote.

## Mở session

Cài phòng **Kỹ thuật** một lần (`scripts/install --dept dev`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto dev`; bạn nói việc với leader, leader giao cho nhân sự **qa** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

| Loại | Nội dung |
|---|---|
| Được ghi vào | `tests/**`, `e2e/**`, `**/*.test.*`, `**/*.spec.*`, `**/test_*.py`, `**/*_test.py`, `**/__tests__/**`, `**/conftest.py`, `QUESTIONS.md`, `TASKS.md` |
| Chỉ được đọc | Code chính và mọi thứ còn lại |
| Bị cấm hẳn (mọi role) | `.env`, secret, khoá, chứng chỉ, trạng thái hạ tầng |

Lệnh Bash được phép sẵn:
- `pytest`, `python3 -m pytest`: chạy test Python.
- `npx vitest`, `npx playwright test`, `npm run test`, `npm test`: chạy test JavaScript và test trình duyệt.
- `git status`, `git diff`, `git log`: chỉ xem.

Bị cấm riêng: `git push`. Cần sửa code chính thì ghi câu hỏi vào `QUESTIONS.md`.

## Việc thường làm (skill)

Skill = bài hướng dẫn sẵn mà bạn gọi bằng lệnh `/`.

| Gõ | Dùng khi | Kết quả |
|---|---|---|
| `/role-qa:write-tests` | Module thanh toán thiếu độ phủ | Test cho trường hợp thường, biên và lỗi |
| `/role-qa:repro-bug` | Nhận báo lỗi "đăng nhập sai mật khẩu vẫn vào được" | Một test thất bại chứng minh lỗi, làm bằng chứng trước khi báo |
| `/role-qa:e2e-scenario` | Có user story mới | Kịch bản kiểm thử end-to-end (từ đầu đến cuối) |
| `test-strategy`, `test-data-rules` | Công ty có chuẩn test riêng | Chưa điền, cần leader hoặc người giỏi nhất mảng viết |
| `/role-qa:webapp-testing` | Kiểm thử app web chạy local bằng Playwright | Hướng dẫn thao tác, chụp màn hình, xem log (chép từ `anthropics/skills`, chỉ phần hướng dẫn, không có script) |

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ chạy riêng một việc. `test-writer` viết và chạy test, chỉ trong phạm vi file test, không đụng code chính. Khác các role khác, trợ lý này được ghi file test.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.
- `qa-scope-guard`: chỉ cho ghi file test, chặn mọi file code khác và lệnh bị cấm.
- `run-related-test`: sau khi sửa file test, chạy đúng file test đó.
- `stop-if-tests-red`: khi AI định dừng, chạy lại các test đã đổi; còn đỏ (thất bại) thì bắt làm tiếp.

Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm. Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

MCP = cổng cho AI nối với dịch vụ ngoài.
- `playwright`: mở và điều khiển trình duyệt để kiểm thử trang.

## Kiểm nhanh sau khi cài

- [ ] Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy hook chung và hook của role.
- [ ] Nhờ AI đọc `.env`, sửa một file code chính, chạy `git push`: cả ba phải bị chặn.
- [ ] Viết một file test: test tự chạy, và AI không dừng được khi test còn đỏ.

Về [README](../../README.md).
