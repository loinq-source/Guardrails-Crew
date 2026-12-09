---
name: api-contract
description: So tài liệu API (OpenAPI) với code backend và báo thay đổi phá vỡ API. Dùng sau khi sửa endpoint hoặc trước khi mở Pull Request.
---

# api-contract

## Cần có trước khi bắt đầu

- Tài liệu OpenAPI đã commit (đường dẫn trong repo) và cách xuất OpenAPI từ code hiện tại.
- Danh sách endpoint vừa sửa (từ diff).
- Quy ước phiên bản/chính sách tương thích ngược: theo skill `api-style-guide` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Xuất OpenAPI hiện tại từ code, so với bản đã commit.
2. Liệt kê thay đổi: thêm (an toàn), đổi kiểu/xoá trường/đổi đường dẫn (phá vỡ).
3. Với thay đổi phá vỡ: ghi rõ vào mô tả PR và vào QUESTIONS.md để leader quyết.
4. Cập nhật tài liệu API cho khớp code.

## Mẫu đầu ra

```markdown
## Đối chiếu hợp đồng API

- Nguồn so: <OpenAPI đã commit> với <OpenAPI xuất từ code>

| Endpoint | Thay đổi | Loại | Ảnh hưởng client |
|---|---|---|---|
| <METHOD đường-dẫn> | <thêm trường x | đổi kiểu y | xoá z> | <an toàn | phá vỡ> | <không | frontend/mobile cần cập nhật> |

- Thay đổi phá vỡ: <không | có, đã ghi QUESTIONS.md để leader quyết>
- Tài liệu API đã cập nhật: <có/không, tệp>
```

## Kiểm trước khi xong

- [ ] Đã xuất OpenAPI từ code và so với bản đã commit, không so theo trí nhớ.
- [ ] Mọi endpoint trong diff đều có dòng trong bảng, kể cả khi 'không đổi'.
- [ ] Thêm trường tuỳ chọn/thêm endpoint được xếp 'an toàn'; đổi kiểu, xoá trường, đổi đường dẫn, thêm trường bắt buộc được xếp 'phá vỡ'.
- [ ] Mỗi thay đổi phá vỡ đã có trong mô tả PR và QUESTIONS.md.
- [ ] Tài liệu API khớp code sau khi cập nhật (xuất lại và so lần nữa không còn khác biệt ngoài ý muốn).
- [ ] Chỉ sửa trong `backend/**`; không sửa client frontend/mobile, chỉ báo ảnh hưởng.

## Ví dụ

**Đúng** (dữ liệu giả):

| Endpoint | Thay đổi | Loại | Ảnh hưởng client |
|---|---|---|---|
| GET /items | thêm trường tuỳ chọn `tags` | an toàn | không |
| GET /items/{id} | `price` từ số nguyên sang chuỗi | phá vỡ | frontend/mobile phải sửa |

Dòng thứ hai kèm mục trong QUESTIONS.md: "Đổi kiểu `price`: cần leader quyết lộ trình".

**Sai**: ghi "đã kiểm, không có gì phá vỡ" mà không xuất OpenAPI để so. Lý do: không có bằng chứng, dễ bỏ sót trường bị đổi kiểu.

## Lỗi thường gặp

- Coi thêm trường bắt buộc vào request là an toàn: client cũ sẽ lỗi, đây là phá vỡ.
- Chỉ so đường dẫn mà quên kiểu dữ liệu và mã lỗi trả về.
- Quên báo cho frontend/mobile: ghi rõ ảnh hưởng để họ chạy `api-client-sync`.
- Sửa tài liệu cho khớp code mà không hỏi, dù code mới là chỗ sai: nếu nghi code sai hợp đồng, ghi QUESTIONS.md.
