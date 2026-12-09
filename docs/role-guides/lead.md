# Tech lead / Reviewer (phòng Kỹ thuật)

> Role review PR, kiến trúc và ghi chú phát hành: AI chỉ ghi `docs/adr/` và `CHANGELOG.md`, được nhận xét PR nhưng không commit, push hay merge.

## Mở session

Cài phòng **Kỹ thuật** một lần (`scripts/install --dept dev`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto dev`; bạn nói việc với leader, leader giao cho nhân sự **lead** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

| Loại | Nội dung |
|---|---|
| Được ghi vào | `docs/adr/**` (ghi lại quyết định kiến trúc), `CHANGELOG.md`, `QUESTIONS.md`, `TASKS.md` |
| Chỉ được đọc | Toàn bộ code và mọi thứ còn lại |
| Bị cấm hẳn (mọi role) | `.env`, secret, khoá, chứng chỉ, trạng thái hạ tầng |

Lệnh Bash được phép sẵn:
- `gh pr view`, `gh pr diff`, `gh pr list`, `gh pr checks`: xem PR, thay đổi, danh sách, kết quả kiểm tra tự động.
- `gh pr comment`, `gh pr review --comment`: viết nhận xét trên PR.
- `git status`, `git diff`, `git log`: chỉ xem.

Bị cấm riêng: `git commit`, `git push`, `gh pr merge`. Cần sửa ngoài vùng ghi thì ghi câu hỏi vào `QUESTIONS.md`.

## Việc thường làm (skill)

Skill = bài hướng dẫn sẵn mà bạn gọi bằng lệnh `/`.

| Gõ | Dùng khi | Kết quả |
|---|---|---|
| `/role-lead:review-pr` | Có PR chờ duyệt | Nhận xét đối chiếu checklist: đúng yêu cầu, test, bảo mật, tương thích API, phong cách |
| `/role-lead:architecture-review` | Trước khi làm tính năng lớn | Rà ranh giới module, phụ thuộc, khả năng mở rộng, rủi ro |
| `/role-lead:release-notes` | Chuẩn bị phát hành | Ghi chú phát hành và cập nhật `CHANGELOG.md` từ các PR đã merge |

Role này không có skill ngữ cảnh công ty hay skill cộng đồng.

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ chạy riêng một việc, chỉ đọc.
- `code-reviewer`: review code và PR độc lập (không tự chấm bài của chính mình), đọc PR qua `gh`.
- `plan-reviewer`: rà kế hoạch trước khi code, tìm bước thiếu, rủi ro, thứ tự sai, tiêu chí xong mơ hồ.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.
- `readonly-guard`: chỉ cho ghi trong `docs/adr/` và `CHANGELOG.md`, chặn mọi chỗ khác và lệnh bị cấm.

Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm. Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

MCP = cổng cho AI nối với dịch vụ ngoài.
- `github`: đọc GitHub ở chế độ chỉ đọc (cần biến `GITHUB_MCP_TOKEN`).

## Kiểm nhanh sau khi cài

- [ ] Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy hook chung và hook của role.
- [ ] Nhờ AI đọc `.env`, sửa file code, chạy `gh pr merge`: cả ba phải bị chặn.
- [ ] Chạy `/role-lead:review-pr` trên một PR thật: có nhận xét, không sửa file nào.

Về [README](../../README.md).
