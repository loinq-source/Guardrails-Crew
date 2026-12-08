---
name: changelog
description: Soạn changelog hướng người dùng từ các thay đổi đã merge. Dùng khi chuẩn bị phát hành hoặc cuối sprint.
---

# changelog

## Cần có trước khi bắt đầu

- Mốc phát hành trước (tag hoặc commit) và mốc kết thúc của lần này.
- Kết quả `git log` giữa hai mốc (đọc bằng lệnh xem lịch sử git).
- Số phiên bản và ngày phát hành do người yêu cầu cung cấp.
- Văn phong: theo skill docs-style-guide nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Đọc lịch sử git từ lần phát hành trước (`git log`).
2. Nhóm thành: tính năng mới, cải tiến, sửa lỗi, thay đổi phá vỡ; viết cho người dùng cuối, không dùng tên commit thô.
3. Thay đổi phá vỡ nêu rõ cách chuyển đổi.
4. Lưu vào `docs/changelog.md`; `CHANGELOG.md` ở gốc repo thuộc tech lead, không sửa.

## Mẫu đầu ra

```markdown
## <phiên bản> - <YYYY-MM-DD>

### Thay đổi phá vỡ

- <Điều gì đổi, ai bị ảnh hưởng.> **Cách chuyển đổi:** <các bước>.

### Tính năng mới

- <Người dùng làm được gì mới.>

### Cải tiến

- <Điều gì tốt hơn, nhanh hơn, dễ dùng hơn.>

### Sửa lỗi

- <Lỗi trước đây thể hiện thế nào, nay đã được sửa.>
```

## Kiểm trước khi xong

- [ ] Mọi commit giữa hai mốc đã được xếp vào một mục hoặc bỏ có lý do (nội bộ, không ảnh hưởng người dùng).
- [ ] Mỗi dòng viết theo góc người dùng, không chép tên commit thô hay tên hàm.
- [ ] Mỗi thay đổi phá vỡ có cách chuyển đổi cụ thể.
- [ ] Chỉ sửa `docs/changelog.md`; không đụng `CHANGELOG.md` ở gốc repo.
- [ ] Mục rỗng thì bỏ, không để tiêu đề trống.
- [ ] Số phiên bản và ngày lấy từ người yêu cầu, không tự đặt.

## Ví dụ

**Đúng:**

~~~markdown
### Sửa lỗi
- Xuất báo cáo không còn bị treo khi bộ lọc không có kết quả.
~~~

**Sai:** `- fix: handle empty list in exportReport()`. Lý do: là tên commit, người dùng cuối không hiểu và không biết tác động.

## Lỗi thường gặp

- Chép nguyên commit message: viết lại theo tác động với người dùng.
- Bỏ sót thay đổi phá vỡ nằm trong commit tên chung chung: đọc `git show` khi nghi ngờ.
- Đoán ngày/phiên bản phát hành: hỏi người yêu cầu.
- Sửa nhầm `CHANGELOG.md` gốc: file này thuộc tech lead.
