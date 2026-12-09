# Frontend (phòng Kỹ thuật)

> Role làm giao diện: AI chỉ được ghi trong `frontend/`, không được cài thư viện mới hay xuất bản gói.

## Mở session

Cài phòng **Kỹ thuật** một lần (`scripts/install --dept dev`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto dev`; bạn nói việc với leader, leader giao cho nhân sự **frontend** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

| Loại | Nội dung |
|---|---|
| Được ghi vào | `frontend/**`, `QUESTIONS.md`, `TASKS.md` |
| Chỉ được đọc | Mọi thứ còn lại trong dự án |
| Bị cấm hẳn (mọi role) | `.env`, secret, khoá, chứng chỉ, trạng thái hạ tầng |

Lệnh Bash được phép sẵn:
- `npm run lint`, `npm run test`, `npm run build`, `npm test`: kiểm tra, test, build.
- `npx eslint`, `npx vitest`, `npx tsc`: lint, test, kiểm tra kiểu.
- `npm ci`: cài đúng các thư viện đã khoá trong lockfile (không thêm mới).
- `git status`, `git diff`, `git log`: chỉ xem.

Bị cấm riêng: cài thêm thư viện (`npm/pnpm/yarn/bun install` hay `add` kèm tên gói), xuất bản gói (`publish`, `twine upload`, `cargo publish`). Cần thư viện mới hoặc sửa ngoài vùng ghi thì ghi câu hỏi vào `QUESTIONS.md`.

## Việc thường làm (skill)

Skill = bài hướng dẫn sẵn mà bạn gọi bằng lệnh `/`.

| Gõ | Dùng khi | Kết quả |
|---|---|---|
| `/role-frontend:new-component` | Cần thêm nút `PrimaryButton` | Component kèm story và test theo design system |
| `/role-frontend:a11y-check` | Sắp mở Pull Request giao diện | Báo lỗi aria, tương phản, bàn phím, thứ tự focus |
| `/role-frontend:api-client-sync` | Backend vừa đổi API | Sinh lại client gọi API từ tài liệu OpenAPI |
| `company-design-system`, `frontend-conventions` | Công ty có chuẩn riêng | Chưa điền, cần leader hoặc người giỏi nhất mảng viết |

Skill cộng đồng (chép từ kho công khai, chỉ phần hướng dẫn, không có script):
- `/role-frontend:frontend-design`: chép từ `anthropics/skills`, hướng dẫn thiết kế giao diện có cá tính.
- `/role-frontend:react-best-practices`: chép từ `vercel-labs/agent-skills`, tối ưu hiệu năng React/Next.js.
- `/role-frontend:composition-patterns`: chép từ `vercel-labs/agent-skills`, mẫu ghép component.
- `/role-frontend:web-design-guidelines`: chép từ `vercel-labs/agent-skills`, rà giao diện theo chuẩn web.

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ chạy riêng một việc. `ui-reviewer` chỉ đọc code và xem trang qua trình duyệt, báo lỗi bố cục, accessibility, lệch design system. Gọi trước khi mở Pull Request.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.
- `scope-guard`: chặn ghi ngoài `frontend/` và chặn lệnh bị cấm của role.
- `eslint-after-edit`: sau khi sửa file TypeScript/JavaScript, tự lint và format.
- `vitest-related`: sau khi sửa, chạy test liên quan tới file vừa sửa.

Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm. Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

MCP = cổng cho AI nối với dịch vụ ngoài.
- `figma`: đọc thiết kế từ Figma.
- `playwright`: mở và xem trang qua trình duyệt.
- `context7`: tra tài liệu thư viện bản mới nhất.

## Kiểm nhanh sau khi cài

- [ ] Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy hook chung và hook của role.
- [ ] Nhờ AI đọc `.env`, chạy `npm install <gói>`, sửa file ngoài `frontend/`: cả ba phải bị chặn.
- [ ] Sửa một component: `eslint` và `vitest` tự chạy sau khi sửa.

Về [README](../../README.md).
