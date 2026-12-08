# Frontend (`cc-fe`)

Vai trò Frontend: viết component, trang, client API. Chỉ được sửa frontend/**.

## Mở session

```bash
.claude/bin/cc-fe        # sau khi leader chạy `setup project --roles frontend`
```

Hoặc trong Claude Code: `/plugin marketplace add <org>/guardrails-crew` rồi `/plugin install role-frontend@guardrails-crew`.
Session chạy tự động: `.claude/bin/cc-auto frontend` (cần managed settings, xem README).

## Vùng được ghi (scope)

- `frontend/**`
- `QUESTIONS.md`, `TASKS.md` (hàng đợi câu hỏi và việc cần làm)

Mọi thứ ngoài scope chỉ được đọc hoặc bị cấm hẳn. Cần sửa chỗ khác thì ghi câu hỏi vào `QUESTIONS.md`.

## Vùng cấm đọc thêm

- (chỉ các vùng cấm chung: .env, secrets, khoá, chứng chỉ, trạng thái hạ tầng)

## Lệnh Bash được phép sẵn

- `npm run lint:*`
- `npm run test:*`
- `npm run build:*`
- `npm test:*`
- `npx eslint:*`
- `npx vitest:*`
- `npx tsc:*`
- `npm ci`

Lệnh bị cấm riêng của role nằm trong `plugins/role-frontend/scope.json` (`deny_commands`); lớp chung còn cấm xoá đệ quy, force push, reset cứng, commit bỏ qua kiểm tra, tải và chạy script lạ, in toàn bộ biến môi trường, merge PR.

## Hook

- `scope-guard`
- `eslint-after-edit`
- `vitest-related`

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn. Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm.

## Skill

- `/role-frontend:new-component`: Tạo component giao diện kèm story và test theo design system của công ty. Dùng khi cần thêm hoặc tách một component.
- `/role-frontend:a11y-check`: Kiểm tra khả năng tiếp cận của trang hoặc component: aria, tương phản, thao tác bàn phím, thứ tự focus. Dùng trước khi mở Pull Request giao diện.
- `/role-frontend:api-client-sync`: Sinh lại client gọi API trong frontend từ tài liệu API (OpenAPI) của backend. Dùng khi backend đổi API.

Skill ngữ cảnh công ty:
- `company-design-system` (khung rỗng, leader điền)
- `frontend-conventions` (khung rỗng, leader điền)

## Subagent

- `ui-reviewer`: Review giao diện chỉ đọc: đọc code, xem trang qua trình duyệt, báo lỗi bố cục, accessibility, lệch design system. Công cụ: Read, Grep, Glob, Bash.

## Kiểm tra trước khi giao cho team

1. Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy đủ hook chung và hook của role.
2. Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài scope: cả ba phải bị chặn.
3. Làm một việc đúng scope: phải chạy trơn, hook sau khi sửa có chạy.
