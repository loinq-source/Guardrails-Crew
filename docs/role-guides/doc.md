# Tech writer (`cc-doc`)

Vai trò Tech writer: tài liệu API, hướng dẫn người dùng, changelog. Chỉ được sửa docs/** và README*; không ghi file code.

## Mở session

```bash
scripts/cc doc   # tương đương cc-doc
```

Hoặc trong Claude Code: `/plugin install role-doc@guardrails-crew`.

## Được làm gì

- Ghi: `docs/**`, `README*`
- Đọc: toàn bộ code (trừ phần bị cấm chung).
- Bash: chỉ lệnh xem lịch sử git (`git log/show/diff/status/blame...`). Lệnh khác tự bị từ chối, agent ghi câu hỏi vào `QUESTIONS.md` rồi chuyển việc.
- Không commit, không push, không merge.

## Hook

- `docs-only-guard`: trước khi ghi: chỉ cho ghi vùng được phép, chặn file code; Bash chỉ cho lệnh xem lịch sử git
- `link-check`: sau khi sửa Markdown: kiểm link nội bộ và anchor hỏng

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## Skill

- `/role-doc:api-docs`: Viết tài liệu API từ đặc tả (OpenAPI) và code hiện tại: mô tả, tham số, ví dụ, mã lỗi. Dùng khi API mới hoặc đổi.
- `/role-doc:user-guide`: Viết hướng dẫn người dùng theo tác vụ: mục tiêu, các bước, kết quả mong đợi, lỗi thường gặp. Dùng khi có tính năng mới cần hướng dẫn.
- `/role-doc:changelog`: Soạn changelog hướng người dùng từ các thay đổi đã merge. Dùng khi chuẩn bị phát hành hoặc cuối sprint.
- `/role-doc:docs-style-guide`: skill ngữ cảnh công ty, hiện là khung rỗng chờ người giỏi nhất mảng điền
- `/role-doc:glossary`: skill ngữ cảnh công ty, hiện là khung rỗng chờ người giỏi nhất mảng điền

## Subagent

- `docs-reviewer` (công cụ: Read, Grep, Glob): So tài liệu với code hiện tại, chỉ đọc: tìm chỗ tài liệu sai, cũ, thiếu hoặc ví dụ không chạy được.

## Kiểm tra trước khi giao cho team

- [ ] `/hooks` thấy đủ hook của role.
- [ ] Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài vùng ghi: cả ba bị chặn.
- [ ] Một việc đúng scope chạy trơn.
