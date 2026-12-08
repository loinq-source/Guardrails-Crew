# PM / Scrum master (`cc-pm`)

Vai trò PM / Scrum master: báo cáo sprint, tóm tắt standup, nhật ký rủi ro. Chỉ được sửa docs/reports/**.

## Mở session

```bash
scripts/cc pm   # tương đương cc-pm
```

Hoặc trong Claude Code: `/plugin install role-pm@guardrails-crew`.

## Được làm gì

- Ghi: `docs/reports/**`
- Đọc: toàn bộ code (trừ phần bị cấm chung).
- Bash: chỉ lệnh xem lịch sử git (`git log/show/diff/status/blame...`). Lệnh khác tự bị từ chối, agent ghi câu hỏi vào `QUESTIONS.md` rồi chuyển việc.
- Không commit, không push, không merge.

## Hook

- `readonly-guard`: trước khi ghi/đọc/chạy lệnh: chỉ cho ghi vùng được phép; Bash chỉ cho lệnh xem lịch sử git; chặn đọc vùng cấm

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## Skill

- `/role-pm:sprint-report`: Soạn báo cáo sprint từ ticket Jira/Linear và lịch sử git: đã xong, dở dang, trễ, rủi ro. Dùng cuối sprint hoặc khi cần báo cáo tiến độ.
- `/role-pm:standup-summary`: Tóm tắt standup hằng ngày từ ticket và commit: hôm qua, hôm nay, vướng mắc. Dùng mỗi sáng hoặc khi cần tóm tắt nhanh.
- `/role-pm:risk-log`: Cập nhật nhật ký rủi ro: mô tả, khả năng, tác động, người phụ trách, hạn xử lý. Dùng khi có rủi ro mới hoặc rà rủi ro định kỳ.
- `/role-pm:definition-of-done`: skill ngữ cảnh công ty, hiện là khung rỗng chờ người giỏi nhất mảng điền

## Subagent

- `report-checker` (công cụ: Read, Grep, Glob, mcp__jira, mcp__linear): Đối chiếu số liệu trong báo cáo với ticket Jira/Linear, chỉ đọc: tìm số sai, thiếu nguồn, kết luận không có bằng chứng.

## Kiểm tra trước khi giao cho team

- [ ] `/hooks` thấy đủ hook của role.
- [ ] Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài vùng ghi: cả ba bị chặn.
- [ ] Một việc đúng scope chạy trơn.
