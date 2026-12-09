---
name: triage-ticket
description: Phân loại ticket hỗ trợ: loại vấn đề, mức độ, team phụ trách, thông tin còn thiếu. Dùng khi có ticket mới hoặc hàng chờ cần xử lý.
---

# triage-ticket

## Cần có trước khi bắt đầu

- Mã ticket hoặc hàng chờ cần xử lý (đọc qua MCP helpdesk, dữ liệu cá nhân đã bị che).
- Kết quả known-issues-lookup cho triệu chứng.
- Danh sách team phụ trách và định nghĩa mức độ: nếu repo chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md; không tự bịa SLA.

## Các bước

1. Đọc ticket qua MCP helpdesk; dữ liệu cá nhân đã bị che, không cố khôi phục.
2. Phân loại: lỗi / câu hỏi / yêu cầu tính năng / sự cố bảo mật; mức độ theo ảnh hưởng (số người, mất dữ liệu, có cách tránh không).
3. Dùng `known-issues-lookup` để xem đã có lỗi trùng chưa; chuyển đúng team kèm tóm tắt và bước tái hiện.
4. Nghi ngờ lộ dữ liệu hoặc bảo mật thì mức cao nhất và ghi QUESTIONS.md cho leader ngay.

## Mẫu đầu ra

```markdown
## Triage <TICKET-0001>

- **Loại:** <lỗi / câu hỏi / yêu cầu tính năng / sự cố bảo mật>
- **Mức độ:** <thấp/vừa/cao/khẩn> - căn cứ: <số người ảnh hưởng, mất dữ liệu hay không, có cách tránh không>
- **Team phụ trách:** <team> - lý do: <...>
- **Lỗi trùng:** <TICKET-xxxx hoặc "chưa thấy">

**Tóm tắt:** <1-2 câu, không có dữ liệu cá nhân>

**Bước tái hiện:**
1. <...>

**Thông tin còn thiếu cần hỏi khách:**
- <phiên bản, thời điểm, thông báo lỗi...>
```

## Kiểm trước khi xong

- [ ] Chọn đúng một loại trong bốn loại.
- [ ] Mức độ có căn cứ ghi rõ (số người, mất dữ liệu, cách tránh).
- [ ] Đã chạy known-issues-lookup và ghi kết quả.
- [ ] Tóm tắt và bước tái hiện không chứa email, số điện thoại, tên khách hay dữ liệu thô.
- [ ] Nghi lộ dữ liệu hoặc bảo mật: mức cao nhất và đã ghi QUESTIONS.md.
- [ ] Không ghi file nào; kết quả nằm trong câu trả lời.

## Ví dụ

**Đúng:**

~~~markdown
- Loại: lỗi
- Mức độ: cao - ít nhất 5 ticket cùng triệu chứng, không có cách tránh
- Team: backend; lỗi trùng: TICKET-0002
- Thiếu: phiên bản ứng dụng, thời điểm xảy ra
~~~

**Sai:** "Khách user_123 (số 090...) báo lỗi, chắc nhẹ." Lý do: nhắc định danh/PII và mức độ không có căn cứ.

## Lỗi thường gặp

- Cố khôi phục dữ liệu bị che: không làm.
- Gán mức độ theo cảm giác: dùng ảnh hưởng thực tế.
- Bỏ qua bước tra lỗi trùng nên chuyển ticket trùng cho team.
- Dán nguyên văn nội dung khách vào tóm tắt: viết lại, bỏ định danh.
