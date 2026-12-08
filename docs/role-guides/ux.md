# UI/UX Designer (`cc-ux`)

Vai trò UI/UX Designer: review thiết kế, đồng bộ token, viết ux-copy. Chỉ được sửa frontend/src/styles/** và design/**.

## Mở session

```bash
scripts/cc ux   # tương đương cc-ux
```

Hoặc trong Claude Code: `/plugin install role-ux@guardrails-crew`.

## Được làm gì

- Ghi: `frontend/src/styles/**`, `design/**`
- Đọc: toàn bộ code (trừ phần bị cấm chung).
- Bash: chỉ lệnh xem lịch sử git (`git log/show/diff/status/blame...`). Lệnh khác tự bị từ chối, agent ghi câu hỏi vào `QUESTIONS.md` rồi chuyển việc.
- Không commit, không push, không merge.

## Hook

- `readonly-guard`: trước khi ghi/đọc/chạy lệnh: chỉ cho ghi vùng được phép; Bash chỉ cho lệnh xem lịch sử git; chặn đọc vùng cấm
- `token-validate`: sau khi sửa file token (`*token*.json|css`): kiểm định dạng, trùng tên, tham chiếu

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## Skill

- `/role-ux:design-review`: So màn hình đã dựng với design system và bản Figma, liệt kê chỗ lệch và lỗi accessibility. Dùng khi review một trang hoặc component trước khi chốt.
- `/role-ux:design-tokens-sync`: Đưa biến Figma thành token trong frontend/src/styles/ và giữ hai bên khớp. Dùng khi designer đổi màu, font, khoảng cách trên Figma.
- `/role-ux:ux-copy`: Viết hoặc sửa nhãn nút, thông báo lỗi, chữ hướng dẫn theo giọng văn thương hiệu. Dùng khi cần chữ cho giao diện.
- `/role-ux:company-design-system`: skill ngữ cảnh công ty, hiện là khung rỗng chờ người giỏi nhất mảng điền
- `/role-ux:visual-qa`: skill ngữ cảnh công ty, hiện là khung rỗng chờ người giỏi nhất mảng điền

## Subagent

- `ux-reviewer` (công cụ: Read, Grep, Glob, mcp__figma, mcp__playwright): Review giao diện chỉ đọc: đọc code, đọc Figma, xem trang qua trình duyệt; báo chỗ lệch thiết kế và lỗi accessibility.

## Kiểm tra trước khi giao cho team

- [ ] `/hooks` thấy đủ hook của role.
- [ ] Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài vùng ghi: cả ba bị chặn.
- [ ] Một việc đúng scope chạy trơn.
