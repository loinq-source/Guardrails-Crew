---
name: ux-copy
description: Viết hoặc sửa nhãn nút, thông báo lỗi, chữ hướng dẫn theo giọng văn thương hiệu. Dùng khi cần chữ cho giao diện.
---

# ux-copy

## Cần có trước khi bắt đầu

- Màn hình, hành động của người dùng và ngữ cảnh (lỗi gì, ở bước nào).
- Giọng văn thương hiệu theo skill company-design-system nếu đã điền, chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.
- Giới hạn độ dài ký tự của giao diện, nếu có.
- Thuật ngữ thống nhất theo skill glossary nếu có.

## Các bước

1. Đọc ngữ cảnh màn hình và giọng văn của công ty (skill `company-design-system` nếu đã có).
2. Nhãn nút là động từ cụ thể; thông báo lỗi nói chuyện gì xảy ra, vì sao, người dùng làm gì tiếp; không đổ lỗi cho người dùng.
3. Đưa 2 phương án ngắn cho mỗi chỗ, nêu phương án khuyến nghị; ghi độ dài tối đa nếu giao diện hạn chế.
4. Lưu bảng chữ vào `design/copy/<màn-hình>.md`; không sửa chuỗi trong code, việc đó của role Frontend.

## Mẫu đầu ra

```markdown
# Chữ giao diện: <màn hình>

Giọng văn: <theo skill company-design-system / chưa có chuẩn>

| Vị trí | Loại | Phương án A | Phương án B | Khuyến nghị | Tối đa |
|---|---|---|---|---|---|
| <vị trí> | nút/lỗi/hướng dẫn | <chữ> | <chữ> | A/B vì <lý do> | <số ký tự> |

## Thông báo lỗi (chuyện gì, vì sao, làm gì tiếp)
- <tình huống>: <chuyện gì xảy ra>. <vì sao>. <việc người dùng làm tiếp>.
```

## Kiểm trước khi xong

- [ ] Mỗi chỗ có đúng 2 phương án và một khuyến nghị kèm lý do.
- [ ] Nhãn nút bắt đầu bằng động từ cụ thể, không dùng 'OK', 'Submit' chung chung.
- [ ] Mỗi thông báo lỗi nói đủ: chuyện gì, vì sao, làm gì tiếp.
- [ ] Không có câu đổ lỗi người dùng ('Bạn nhập sai').
- [ ] Phương án nằm trong giới hạn độ dài đã ghi.
- [ ] Thuật ngữ nhất quán giữa các chỗ.
- [ ] Lưu ở design/copy/<màn-hình>.md; không sửa chuỗi trong code.

## Ví dụ

Đúng: Lỗi: "Chưa lưu được hồ sơ vì mất kết nối. Kiểm tra mạng rồi bấm Thử lại." Nút: "Thử lại".

Sai: "Lỗi! Bạn nhập sai dữ liệu." Không nói lỗi gì, ở đâu, làm gì tiếp, lại đổ lỗi cho người dùng.

## Lỗi thường gặp

- Nhãn nút chung chung: dùng động từ gắn với kết quả ('Lưu hồ sơ').
- Thông báo lỗi chỉ có mã: thêm cách xử lý.
- Sửa thẳng chuỗi trong code: ngoài scope, ghi bảng chữ để Frontend áp dụng.
- Một chỗ dùng nhiều từ cho cùng khái niệm: đối chiếu thuật ngữ thống nhất.
