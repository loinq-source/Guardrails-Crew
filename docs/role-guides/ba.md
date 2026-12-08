# BA / Product Owner (`cc-ba`)

Vai trò BA / Product Owner: viết user story, đặc tả từ biên bản họp, phân tích tác động. Chỉ được sửa docs/specs/**.

## Mở session

```bash
scripts/cc ba   # tương đương cc-ba
```

Hoặc trong Claude Code: `/plugin install role-ba@guardrails-crew`.

## Được làm gì

- Ghi: `docs/specs/**`
- Đọc: toàn bộ code (trừ phần bị cấm chung).
- Bash: chỉ lệnh xem lịch sử git (`git log/show/diff/status/blame...`). Lệnh khác tự bị từ chối, agent ghi câu hỏi vào `QUESTIONS.md` rồi chuyển việc.
- Không commit, không push, không merge.

## Hook

- `docs-only-guard`: trước khi ghi: chỉ cho ghi vùng được phép, chặn file code; Bash chỉ cho lệnh xem lịch sử git

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## Skill

- `/role-ba:write-user-story`: Viết user story kèm tiêu chí chấp nhận dạng Given/When/Then vào docs/specs/. Dùng khi có yêu cầu mới cần biến thành việc làm được.
- `/role-ba:spec-from-meeting`: Chuyển biên bản họp thành đặc tả: quyết định, yêu cầu, câu hỏi mở, việc phải làm. Dùng khi có biên bản hoặc ghi chú họp cần chốt thành tài liệu.
- `/role-ba:impact-analysis`: Đọc code để ước phạm vi ảnh hưởng của một thay đổi yêu cầu: module, API, dữ liệu, test bị chạm. Dùng trước khi ước lượng hoặc chốt thay đổi.
- `/role-ba:story-template`: skill ngữ cảnh công ty, hiện là khung rỗng chờ người giỏi nhất mảng điền
- `/role-ba:definition-of-done`: skill ngữ cảnh công ty, hiện là khung rỗng chờ người giỏi nhất mảng điền

## Subagent

- `requirement-checker` (công cụ: Read, Grep, Glob): Rà yêu cầu chỉ đọc: tìm chỗ mâu thuẫn, thiếu, mơ hồ hoặc không kiểm thử được trong đặc tả và user story.

## Kiểm tra trước khi giao cho team

- [ ] `/hooks` thấy đủ hook của role.
- [ ] Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài vùng ghi: cả ba bị chặn.
- [ ] Một việc đúng scope chạy trơn.
