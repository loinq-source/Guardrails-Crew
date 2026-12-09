---
name: api-client-sync
description: Sinh lại client gọi API trong frontend từ tài liệu API (OpenAPI) của backend. Dùng khi backend đổi API.
---

# api-client-sync

## Cần có trước khi bắt đầu

- Đường dẫn OpenAPI của backend (chỉ đọc) và phiên bản/thay đổi vừa có.
- Công cụ/lệnh sinh client mà dự án đã dùng (xem `package.json`, tài liệu trong `frontend/`).
- Danh sách nơi gọi API trong `frontend/` có thể bị ảnh hưởng.

## Các bước

1. Đọc OpenAPI của backend (chỉ đọc, không sửa backend).
2. Chạy công cụ sinh client của dự án, kết quả vào `frontend/`.
3. Sửa chỗ gọi API bị ảnh hưởng, chạy test và `/verify`.
4. Nếu OpenAPI thiếu hoặc sai, ghi vào QUESTIONS.md thay vì tự sửa backend.

## Mẫu đầu ra

```markdown
## Đồng bộ client API

- OpenAPI nguồn: <đường dẫn>
- Lệnh sinh client: <lệnh của dự án>
- Tệp client thay đổi: <danh sách>
- Thay đổi API ảnh hưởng: <endpoint: thêm|đổi|xoá>
- Chỗ gọi đã sửa: <tệp: lý do>
- OpenAPI thiếu/sai: <không | mô tả, đã ghi QUESTIONS.md>
- Đã chạy: <typecheck>, <test> -> <kết quả>
```

## Kiểm trước khi xong

- [ ] Chỉ đọc OpenAPI của backend, không sửa gì ngoài `frontend/**`.
- [ ] Client được sinh bằng đúng lệnh của dự án, không sửa tay tệp sinh tự động.
- [ ] Mọi chỗ gọi endpoint bị đổi/xoá đã được cập nhật; không còn lỗi kiểu khi chạy `tsc`.
- [ ] Test liên quan xanh; đã chạy `/verify`.
- [ ] Nếu OpenAPI thiếu hoặc sai, đã ghi QUESTIONS.md thay vì tự sửa backend.
- [ ] Không thêm gói mới để sinh client; nếu cần, ghi QUESTIONS.md.

## Ví dụ

**Đúng** (dữ liệu giả):

Backend đổi `GET /items/{id}`: `price` thành chuỗi. Chạy lệnh sinh client, `tsc` báo 2 chỗ dùng `price` như số. Sửa 2 chỗ, thêm test định dạng giá, ghi trong báo cáo "Thay đổi API ảnh hưởng: GET /items/{id}, price đổi kiểu".

**Sai**: sửa tay tệp client sinh tự động cho hết lỗi kiểu, hoặc mở `backend/` sửa OpenAPI cho khớp. Lý do: lần sinh sau mất chỉnh sửa, và role frontend không được sửa backend.

## Lỗi thường gặp

- Sửa tay tệp sinh tự động: sửa ở nguồn hoặc cách sinh, không sửa kết quả.
- Tin OpenAPI mà không xem có lỗi thời không: nếu nghi sai, ghi QUESTIONS.md.
- Quên xử lý trường hợp endpoint bị xoá: tìm mọi chỗ gọi bằng tìm kiếm, không chỉ dựa lỗi biên dịch.
- Bỏ qua test sau khi sinh: kiểu đúng chưa chắc hành vi đúng.
