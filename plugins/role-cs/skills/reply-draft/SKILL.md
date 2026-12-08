---
name: reply-draft
description: Soạn bản nháp trả lời khách hàng, người gửi duyệt rồi mới gửi. Dùng khi đã triage xong và cần câu trả lời.
---

# reply-draft

## Cần có trước khi bắt đầu

- Ticket đã triage (dữ liệu cá nhân đã bị che) và kết quả known-issues-lookup.
- Điều đã được team xác nhận: cách khắc phục, mốc thời gian.
- Giọng thương hiệu, SLA, chính sách (hoàn tiền, bồi thường): chưa có skill nào quy định, nên nói rõ chưa có chuẩn và ghi QUESTIONS.md; không tự bịa.

## Các bước

1. Đọc ticket đã che dữ liệu cá nhân và kết quả tra lỗi đã biết.
2. Viết ngắn, đúng giọng thương hiệu: ghi nhận vấn đề, giải pháp hoặc bước tiếp theo, mốc thời gian chỉ khi có căn cứ.
3. Không hứa điều chưa được team xác nhận; không dán dữ liệu cá nhân hay nội dung kỹ thuật nội bộ.
4. Trả bản nháp trong cuộc trò chuyện để người gửi sửa và gửi; không tự gửi.

## Mẫu đầu ra

```markdown
**Bản nháp trả lời <TICKET-0001> (chờ người gửi duyệt, chưa gửi)**

---
Chào <cách xưng hô theo ticket>,

<Ghi nhận vấn đề bằng lời của bạn, một câu.>

<Giải pháp hoặc bước tiếp theo, đánh số nếu nhiều bước.>

<Mốc thời gian: chỉ khi team đã xác nhận.>

<Nếu cần thêm thông tin: liệt kê cụ thể.>

Trân trọng,
<tên người gửi>
---

**Ghi chú cho người gửi:** <điều chưa xác nhận, chỗ cần sửa trước khi gửi>
```

## Kiểm trước khi xong

- [ ] Có ghi nhận vấn đề, và giải pháp hoặc bước tiếp theo.
- [ ] Mốc thời gian chỉ xuất hiện khi có xác nhận của team.
- [ ] Không hứa hoàn tiền, bồi thường, tính năng chưa được xác nhận.
- [ ] Không có dữ liệu cá nhân, đường dẫn code, tên hệ thống nội bộ.
- [ ] Có ghi chú cho người gửi nêu điều chưa chắc.
- [ ] Chỉ trả bản nháp trong cuộc trò chuyện; không tự gửi.

## Ví dụ

**Đúng** (trích):

~~~markdown
Chào bạn, mình đã ghi nhận lỗi không đăng nhập được. Bạn thử đăng xuất rồi đăng nhập lại; nếu vẫn lỗi, bạn gửi giúp mình phiên bản ứng dụng nhé.
~~~

**Sai:** "Lỗi sẽ được sửa trong 24 giờ và bạn được hoàn tiền tháng này." Lý do: hứa mốc thời gian và hoàn tiền khi chưa ai xác nhận.

## Lỗi thường gặp

- Hứa theo thói quen ("sớm nhất có thể", "trong hôm nay"): bỏ nếu không có căn cứ.
- Lặp lại thông tin cá nhân của khách trong câu trả lời.
- Đưa thuật ngữ kỹ thuật nội bộ: dùng lời khách hiểu được.
- Không nêu điều còn thiếu để người gửi bổ sung.
