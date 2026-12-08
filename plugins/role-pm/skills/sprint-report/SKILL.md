---
name: sprint-report
description: Soạn báo cáo sprint từ ticket Jira/Linear và lịch sử git: đã xong, dở dang, trễ, rủi ro. Dùng cuối sprint hoặc khi cần báo cáo tiến độ.
---

# sprint-report

## Cần có trước khi bắt đầu

- Số sprint và khoảng ngày bắt đầu/kết thúc.
- Quyền đọc ticket qua MCP Jira/Linear của sprint đó.
- Khoảng thời gian cho `git log` khớp sprint.
- Tiêu chí hoàn thành: theo skill definition-of-done nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Đọc ticket của sprint qua MCP Jira/Linear (chỉ đọc) và `git log` cùng khoảng thời gian.
2. Số liệu (tổng, xong, dở, trễ) phải đếm từ ticket thật; ghi rõ nguồn và thời điểm lấy.
3. Với việc trễ hoặc kẹt nêu nguyên nhân có bằng chứng; không đoán nguyên nhân.
4. Lưu vào `docs/reports/sprint-<số>.md`, rồi nhờ subagent `report-checker` đối chiếu số liệu với ticket.

## Mẫu đầu ra

```markdown
# Báo cáo sprint <số>

**Giai đoạn:** <ngày bắt đầu> đến <ngày kết thúc>.
**Nguồn:** <Jira/Linear, bộ lọc dùng>, lấy lúc <thời điểm>; `git log` <khoảng>.

## Tóm tắt số liệu

| Tổng | Xong | Dở dang | Trễ/kẹt |
|------|------|---------|---------|
| <n> | <n> | <n> | <n> |

## Đã xong

- <TICKET-0001> <tiêu đề>

## Dở dang

- <TICKET-0002> <tiêu đề>: <trạng thái hiện tại>

## Trễ hoặc kẹt

- <TICKET-0003> <tiêu đề>: <nguyên nhân + bằng chứng (link/commit)>

## Rủi ro

- <rủi ro>: <nguồn>; chi tiết ở `docs/reports/risk-log.md`.

## Câu hỏi cần quyết định

- <nếu có, cũng ghi vào QUESTIONS.md>
```

## Kiểm trước khi xong

- [ ] Tổng = xong + dở dang + trễ/kẹt, đã đếm lại từ danh sách ticket.
- [ ] Ghi rõ nguồn và thời điểm lấy số liệu.
- [ ] Mỗi việc trễ/kẹt có nguyên nhân kèm bằng chứng; chưa rõ thì ghi "chưa rõ nguyên nhân".
- [ ] Không có ticket hay commit nào bịa; mọi mã đều có trong nguồn.
- [ ] File lưu đúng `docs/reports/sprint-<số>.md`; không sửa ticket.
- [ ] Đã nhờ subagent report-checker đối chiếu số liệu.

## Ví dụ

**Đúng:**

~~~markdown
| Tổng | Xong | Dở dang | Trễ/kẹt |
|------|------|---------|---------|
| 12 | 8 | 3 | 1 |

- TICKET-0003 Đăng nhập SSO: chờ khóa từ đối tác từ 05/12 (comment trong ticket).
~~~

**Sai:** "TICKET-0003 trễ vì dev làm chậm." Lý do: đoán nguyên nhân, không có bằng chứng trong ticket hay commit.

## Lỗi thường gặp

- Lấy số từ trí nhớ hoặc báo cáo cũ: đếm lại từ ticket.
- Không ghi thời điểm lấy dữ liệu nên số bị lệch mà không ai biết.
- Quy lỗi cho người: chỉ nêu sự kiện có dấu vết.
- Gộp việc ngoài sprint vào tổng.
