---
name: known-issues-lookup
description: Tra lỗi đã biết và cách khắc phục từ tài liệu, lịch sử git và ticket. Dùng khi cần biết một triệu chứng đã có lời giải chưa.
---

# known-issues-lookup

## Cần có trước khi bắt đầu

- Triệu chứng, thông báo lỗi hoặc tên tính năng (đã bỏ dữ liệu cá nhân).
- Phiên bản của khách nếu biết.

## Các bước

1. Tìm theo triệu chứng, thông báo lỗi, tên tính năng trong `docs/` và ticket đã đóng.
2. Dùng `git log` để biết lỗi đã sửa ở phiên bản nào.
3. Trả về: lỗi trùng (kèm link ticket), trạng thái, cách tạm thời, phiên bản sửa; không có thì nói rõ là chưa thấy, đừng bịa.
4. Không ghi vào repo; kết quả trả lời trực tiếp.

## Mẫu đầu ra

```markdown
## Tra lỗi đã biết: <triệu chứng>

- **Kết quả:** <có lỗi trùng / chưa thấy>
- **Lỗi trùng:** <TICKET-xxxx, link> - trạng thái: <mở/đã sửa>
- **Cách tạm thời:** <bước, hoặc "chưa có">
- **Phiên bản sửa:** <phiên bản, nguồn: commit/tài liệu> hoặc "chưa sửa"
- **Nguồn đã tìm:** <`docs/...`, ticket đã đóng, `git log`>
- **Độ chắc chắn:** <chắc / chỉ gần giống - nêu điểm khác>
```

## Kiểm trước khi xong

- [ ] Đã tìm cả ba nguồn: `docs/`, ticket đã đóng, `git log`.
- [ ] Mỗi lỗi trùng đều có link ticket thật.
- [ ] Phiên bản sửa dựa trên commit hoặc tài liệu cụ thể.
- [ ] Không có lỗi trùng thì nói rõ "chưa thấy", không đưa cách khắc phục suy đoán.
- [ ] Trường hợp chỉ gần giống được ghi rõ điểm khác.

## Ví dụ

**Đúng:**

~~~markdown
- Kết quả: có lỗi trùng
- Lỗi trùng: TICKET-0002 (đã sửa)
- Cách tạm thời: đăng xuất rồi đăng nhập lại
- Phiên bản sửa: 2.4.1 (commit a1b2c3d)
~~~

**Sai:** "Chắc là lỗi cache, xóa cache sẽ hết." Lý do: không có nguồn, đây là suy đoán trình bày như sự thật.

## Lỗi thường gặp

- Khớp theo một từ khóa rồi kết luận: thử cả thông báo lỗi và tên tính năng.
- Nhầm lỗi gần giống với lỗi trùng.
- Bịa phiên bản sửa: không thấy trong git thì ghi không rõ.
- Đưa chi tiết nội bộ (đường dẫn code, tên bảng) vào kết quả định chuyển cho khách.
