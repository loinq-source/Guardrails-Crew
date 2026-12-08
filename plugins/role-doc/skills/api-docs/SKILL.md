---
name: api-docs
description: Viết tài liệu API từ đặc tả (OpenAPI) và code hiện tại: mô tả, tham số, ví dụ, mã lỗi. Dùng khi API mới hoặc đổi.
---

# api-docs

## Cần có trước khi bắt đầu

- Đặc tả API (OpenAPI/Swagger) và đường dẫn code route liên quan.
- Phạm vi: endpoint nào mới hoặc đổi; phiên bản API.
- Cách xác thực của API (đọc từ đặc tả/code, không đoán).
- Quy ước văn phong: theo skill docs-style-guide nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Đọc đặc tả API và code route liên quan (chỉ đọc); chỗ đặc tả và code lệch nhau thì ghi vào QUESTIONS.md, không tự chọn bên.
2. Với mỗi endpoint: mục đích, phương thức và đường dẫn, tham số, ví dụ yêu cầu/phản hồi, mã lỗi.
3. Ví dụ chỉ dùng dữ liệu giả; không chép giá trị thật từ log hay cấu hình.
4. Lưu vào `docs/api/`; hook link-check chạy sau mỗi lần lưu, còn link hỏng thì sửa.

## Mẫu đầu ra

```markdown
# <Tên nhóm endpoint>

> Phiên bản API: <v1>. Nguồn: <đường dẫn đặc tả>, <đường dẫn code route>.

## <METHOD> <đường-dẫn>

<Một câu: endpoint này làm gì, dùng khi nào.>

**Xác thực:** <cách xác thực theo đặc tả>

### Tham số

| Tên | Vị trí (path/query/body) | Kiểu | Bắt buộc | Mô tả |
|-----|--------------------------|------|----------|-------|
| <tên> | <vị trí> | <kiểu> | <có/không> | <mô tả> |

### Ví dụ yêu cầu

~~~bash
curl -X <METHOD> "https://api.example.com/<đường-dẫn>" \
  -H "Authorization: Bearer <TOKEN_GIẢ>" \
  -d '<JSON giả>'
~~~

### Ví dụ phản hồi (<mã HTTP>)

~~~json
<JSON giả khớp lược đồ phản hồi>
~~~

### Mã lỗi

| Mã | Khi nào | Thông điệp |
|----|---------|-----------|
| <mã> | <điều kiện> | <thông điệp theo code> |
```

## Kiểm trước khi xong

- [ ] Mỗi endpoint trong phạm vi có đủ: mục đích, phương thức + đường dẫn, tham số, ví dụ yêu cầu, ví dụ phản hồi, mã lỗi.
- [ ] Tên tham số, kiểu, bắt buộc khớp đặc tả và code; chỗ lệch đã ghi QUESTIONS.md.
- [ ] Mọi giá trị trong ví dụ là dữ liệu giả (example.com, user_123); không có token hay khóa thật.
- [ ] Mã lỗi liệt kê đều có trong code hoặc đặc tả, không thêm từ trí nhớ.
- [ ] File nằm trong `docs/api/`; link-check không còn link hỏng.

## Ví dụ

**Đúng** (trích):

~~~markdown
## GET /v1/users/{user_id}

Lấy thông tin một người dùng theo mã.

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|-----|--------|------|----------|-------|
| user_id | path | string | có | Mã người dùng, ví dụ `user_123` |

Lỗi: 404 `user_not_found` khi mã không tồn tại.
~~~

**Sai:** ví dụ có `Authorization: Bearer eyJ...` chép từ log, hoặc ghi lỗi 429 trong khi code không có giới hạn tốc độ. Lý do: lộ secret thật và nêu hành vi không có trong nguồn.

## Lỗi thường gặp

- Chép ví dụ từ log hoặc cấu hình: thay bằng giá trị giả ngay từ đầu.
- Tin đặc tả mà không đọc code (hoặc ngược lại): đối chiếu cả hai, lệch thì hỏi.
- Mô tả lặp tên tham số (`id: là id`): viết ý nghĩa và định dạng.
- Bỏ sót mã lỗi và điều kiện sinh ra nó.
- Quên chạy lại kiểm link sau khi đổi tên mục.
