---
name: standup-summary
description: Tóm tắt standup hằng ngày từ ticket và commit: hôm qua, hôm nay, vướng mắc. Dùng mỗi sáng hoặc khi cần tóm tắt nhanh.
---

# standup-summary

## Cần có trước khi bắt đầu

- Ngày cần tóm tắt và khoảng 24 giờ qua.
- Thay đổi ticket (Jira/Linear qua MCP) và commit trong khoảng đó.
- Danh sách thành viên cần tóm tắt (nếu muốn lọc).

## Các bước

1. Lấy thay đổi ticket và commit trong 24 giờ qua; không bịa việc không có trong nguồn.
2. Chia theo người: đã làm, sẽ làm, vướng mắc (chỉ những gì có dấu vết trong ticket/commit).
3. Việc có vẻ đứng yên quá 2 ngày hoặc phụ thuộc chưa xong thì đánh dấu để hỏi lại, không kết luận.
4. Lưu vào `docs/reports/standup/<ngày>.md`.

## Mẫu đầu ra

```markdown
# Standup <YYYY-MM-DD>

**Nguồn:** ticket thay đổi và commit từ <thời điểm> đến <thời điểm>.

## <Tên thành viên>

- **Đã làm:** <TICKET-0001> <việc>, commit <mã ngắn>
- **Sẽ làm:** <việc có trong ticket đang mở>
- **Vướng mắc:** <chỉ khi có dấu vết trong ticket/commit>

## Cần hỏi lại

- <TICKET-0002>: không có thay đổi từ <ngày>, hỏi <tên> tình hình.
```

## Kiểm trước khi xong

- [ ] Mỗi mục "Đã làm" có ticket hoặc commit tương ứng.
- [ ] Mục "Sẽ làm" lấy từ ticket đang mở, không tự suy diễn kế hoạch.
- [ ] Việc đứng yên quá 2 ngày hoặc phụ thuộc chưa xong nằm ở "Cần hỏi lại", không kết luận là bị kẹt.
- [ ] Người không có hoạt động ghi "không có dấu vết", không bịa việc.
- [ ] File lưu đúng `docs/reports/standup/<ngày>.md`.

## Ví dụ

**Đúng:**

~~~markdown
## Nguyen Van A
- **Đã làm:** TICKET-0001 sửa lỗi phân trang, commit a1b2c3d
- **Sẽ làm:** TICKET-0004 (đang mở)
- **Vướng mắc:** không có dấu vết
~~~

**Sai:** "A có vẻ bị kẹt ở TICKET-0004 vì khó." Lý do: suy đoán; nếu không có thay đổi thì đưa vào "Cần hỏi lại".

## Lỗi thường gặp

- Điền cho đủ người bằng việc tự nghĩ ra: ghi rõ không có dấu vết.
- Kết luận nguyên nhân kẹt: chỉ đánh dấu để hỏi.
- Lấy sai khoảng thời gian (múi giờ): ghi thời điểm đầu/cuối.
- Ghi đè file ngày trước: mỗi ngày một file.
