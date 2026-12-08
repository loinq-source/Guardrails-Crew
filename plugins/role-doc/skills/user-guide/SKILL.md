---
name: user-guide
description: Viết hướng dẫn người dùng theo tác vụ: mục tiêu, các bước, kết quả mong đợi, lỗi thường gặp. Dùng khi có tính năng mới cần hướng dẫn.
---

# user-guide

## Cần có trước khi bắt đầu

- Người đọc là ai và họ muốn hoàn thành việc gì (một tác vụ mỗi trang).
- Đặc tả hoặc code của tính năng để xác minh các bước.
- Thuật ngữ: theo skill glossary nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.
- Văn phong: theo skill docs-style-guide nếu đã điền; chưa có thì ghi rõ chưa có chuẩn.

## Các bước

1. Xác định người đọc và việc họ muốn làm; đọc đặc tả và thử luồng qua code/tài liệu có sẵn.
2. Mỗi tác vụ một trang: điều kiện cần, các bước đánh số (một hành động mỗi bước), kết quả mong đợi, xử lý lỗi thường gặp.
3. Dùng thuật ngữ nhất quán với `docs/glossary.md` nếu có.
4. Lưu vào `docs/guides/`; không ghi file code; nhờ subagent `docs-reviewer` so với code hiện tại.

## Mẫu đầu ra

```markdown
# <Làm gì: động từ + đối tượng>

**Dành cho:** <người đọc>. **Mục tiêu:** <kết quả họ đạt được>.

## Điều kiện cần

- <quyền, tài khoản, cài đặt phải có trước>

## Các bước

1. <Một hành động, nêu rõ nút/menu theo đúng tên trên giao diện.>
2. <...>
3. <...>

## Kết quả mong đợi

<Người dùng thấy gì khi làm đúng.>

## Lỗi thường gặp

| Dấu hiệu | Nguyên nhân | Cách xử lý |
|----------|-------------|-----------|
| <thông báo/hiện tượng> | <nguyên nhân có căn cứ> | <bước sửa> |

## Xem thêm

- <link tới trang liên quan>
```

## Kiểm trước khi xong

- [ ] Một trang chỉ có một tác vụ.
- [ ] Mỗi bước đánh số và chứa đúng một hành động.
- [ ] Tên nút/menu khớp code hoặc giao diện hiện tại.
- [ ] Có đủ: điều kiện cần, kết quả mong đợi, ít nhất một lỗi thường gặp (hoặc ghi rõ chưa có dữ liệu lỗi).
- [ ] Thuật ngữ nhất quán trong cả trang.
- [ ] File nằm trong `docs/guides/`; link-check sạch.

## Ví dụ

**Đúng** (trích):

~~~markdown
## Các bước
1. Mở **Cài đặt** > **Thông báo**.
2. Bật công tắc **Email tuần**.
3. Chọn **Lưu**.

## Kết quả mong đợi
Hiện thông báo "Đã lưu" và công tắc ở trạng thái bật.
~~~

**Sai:** "Vào cài đặt, bật thông báo rồi lưu lại và kiểm tra xem đã nhận email chưa." Lý do: gộp nhiều hành động vào một câu, không nêu tên nút, không có kết quả kiểm được.

## Lỗi thường gặp

- Viết theo cấu trúc code thay vì theo việc người dùng làm.
- Gộp nhiều hành động vào một bước: tách ra.
- Đoán tên nút: đối chiếu code hoặc tài liệu giao diện, không chắc thì ghi QUESTIONS.md.
- Thiếu phần lỗi thường gặp vì chưa có dữ liệu: ghi rõ chưa có, đừng bịa.
