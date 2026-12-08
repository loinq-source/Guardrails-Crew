---
name: risk-log
description: Cập nhật nhật ký rủi ro: mô tả, khả năng, tác động, người phụ trách, hạn xử lý. Dùng khi có rủi ro mới hoặc rà rủi ro định kỳ.
---

# risk-log

## Cần có trước khi bắt đầu

- Nhật ký hiện tại `docs/reports/risk-log.md` (nếu chưa có thì tạo theo khung dưới đây).
- Ticket và commit mới kể từ lần rà trước.
- Người phụ trách và hạn do người yêu cầu cung cấp hoặc lấy từ ticket; không tự gán.
- Tiêu chí hoàn thành: theo skill definition-of-done nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Đọc nhật ký hiện tại `docs/reports/risk-log.md` và ticket/commit mới để phát hiện rủi ro mới hoặc đã đổi.
2. Mỗi rủi ro: mô tả, khả năng, tác động, người phụ trách, hạn, trạng thái; rủi ro đã đóng thì giữ lại và ghi ngày đóng.
3. Rủi ro cần quyết định của leader thì ghi thêm vào QUESTIONS.md.
4. Chỉ sửa file nhật ký rủi ro, không sửa ticket.

## Mẫu đầu ra

```markdown
# Nhật ký rủi ro

Cập nhật lần cuối: <YYYY-MM-DD>.

| Mã | Mô tả | Khả năng | Tác động | Người phụ trách | Hạn xử lý | Trạng thái | Ngày đóng |
|----|-------|----------|----------|-----------------|-----------|-----------|-----------|
| R-001 | <rủi ro + nguồn bằng chứng> | <thấp/vừa/cao> | <thấp/vừa/cao> | <tên> | <YYYY-MM-DD> | <mở/theo dõi/đóng> | <ngày hoặc trống> |

## Ghi chú rà soát

- <YYYY-MM-DD>: <thay đổi gì và dựa vào ticket/commit nào>
```

## Kiểm trước khi xong

- [ ] Mỗi rủi ro có đủ: mô tả, khả năng, tác động, người phụ trách, hạn, trạng thái.
- [ ] Mỗi rủi ro mới hoặc đổi có dẫn nguồn (ticket/commit).
- [ ] Rủi ro đã đóng vẫn còn trong bảng, có ngày đóng.
- [ ] Rủi ro cần leader quyết định đã ghi thêm vào QUESTIONS.md.
- [ ] Chỉ sửa `docs/reports/risk-log.md`; không sửa ticket.

## Ví dụ

**Đúng:**

~~~markdown
| R-003 | Thư viện thanh toán sắp hết hỗ trợ (TICKET-0007) | vừa | cao | Tran Thi B | 2026-12-20 | mở | |
~~~

**Sai:** xóa dòng R-002 khi rủi ro đã xử lý xong. Lý do: phải giữ lại, chuyển trạng thái "đóng" và ghi ngày đóng.

## Lỗi thường gặp

- Xóa rủi ro đã đóng: giữ lại và ghi ngày đóng.
- Tự gán người phụ trách hay hạn: hỏi hoặc để trống kèm ghi chú.
- Mô tả mơ hồ ("có thể trễ"): nêu điều gì, vì sao, bằng chứng.
- Đánh giá khả năng/tác động theo cảm tính không ghi căn cứ.
