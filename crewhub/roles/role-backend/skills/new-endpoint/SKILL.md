---
name: new-endpoint
description: Tạo endpoint mới gồm route, schema, service và test theo mẫu của backend. Dùng khi cần thêm API hoặc mở rộng một API có sẵn.
---

# new-endpoint

## Cần có trước khi bắt đầu

- Yêu cầu: phương thức, đường dẫn, ai được gọi, dữ liệu vào/ra, mã lỗi cần có.
- Một endpoint tương tự trong `backend/` để làm mẫu (route, schema, service, test).
- Chuẩn đặt tên, phân trang, định dạng lỗi: theo skill `api-style-guide` và `error-codes` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi vào QUESTIONS.md.
- Quy ước cấu trúc thư mục, xác thực, ghi log: theo skill `backend-conventions` nếu đã điền; chưa có thì ghi QUESTIONS.md.

## Các bước

1. Đọc `backend-conventions` và `api-style-guide` trước.
2. Tìm một endpoint tương tự trong `backend/` làm mẫu.
3. Viết schema (request, response), service chứa logic, route mỏng chỉ gọi service.
4. Viết test cho trường hợp thường, biên và lỗi; dùng mã lỗi trong `error-codes`.
5. Chạy `ruff` và `pytest` cho module vừa sửa rồi `/verify`.

## Mẫu đầu ra

```markdown
## Endpoint: <METHOD> <đường-dẫn>

- Mục đích: <một câu>
- Xác thực/quyền: <ai được gọi, theo cơ chế sẵn có của dự án>
- Request: <trường, kiểu, bắt buộc/tuỳ chọn, giới hạn>
- Response thành công: <mã HTTP, trường trả về>
- Lỗi: <tình huống> -> <mã HTTP + mã lỗi theo error-codes>
- Tệp đã thêm/sửa: <route>, <schema>, <service>, <test>
- Thay đổi phá vỡ API: <không | có: mô tả, đã ghi QUESTIONS.md>
- Đã chạy: <lệnh ruff>, <lệnh pytest> -> <kết quả>
- Câu hỏi còn mở: <không | xem QUESTIONS.md>
```

## Kiểm trước khi xong

- [ ] Route mỏng: chỉ nhận request, gọi service, trả response; không chứa logic nghiệp vụ.
- [ ] Schema request và response khai báo rõ kiểu, trường bắt buộc, giới hạn.
- [ ] Có test cho trường hợp thường, ít nhất một biên (rỗng/trùng/lớn nhất) và ít nhất một lỗi.
- [ ] Mã lỗi lấy từ `error-codes` nếu đã điền; nếu chưa có chuẩn thì đã ghi QUESTIONS.md.
- [ ] Kiểm quyền ở endpoint, không tin dữ liệu người dùng gửi lên.
- [ ] Mọi thay đổi nằm trong `backend/**`; không đọc hay sửa `.env*`.
- [ ] `ruff` và `pytest` của module vừa sửa đều xanh; đã chạy `/verify`.

## Ví dụ

**Đúng** (ví dụ minh hoạ, theo framework của dự án):

~~~python
# route mỏng
def get_order(order_id: int):
    return order_service.get_order(order_id)   # logic nằm trong service

# service
def get_order(order_id: int):
    order = repo.find(order_id)
    if order is None:
        raise NotFound("ORDER_NOT_FOUND")      # mã lấy từ error-codes
    return order
~~~

Test: `test_get_order_ok`, `test_get_order_not_found`, `test_get_order_invalid_id`.

**Sai**: viết truy vấn DB và tính tiền ngay trong route, chỉ có test "trả 200". Lý do: không tái dùng được, không test được từng lớp và không kiểm được đường lỗi.

## Lỗi thường gặp

- Tự đặt mã lỗi/định dạng phân trang khi dự án chưa có chuẩn: ghi QUESTIONS.md thay vì tự quyết.
- Đổi tên/kiểu trường của endpoint đang dùng: là thay đổi phá vỡ, chạy `/role-backend:api-contract` và báo leader.
- Chỉ test đường thành công: luôn thêm ít nhất một test lỗi và một biên.
- Trả nguyên đối tượng DB ra response: dễ lộ trường nhạy cảm, hãy trả qua schema response.
- Dùng dữ liệu thật trong test: chỉ dùng dữ liệu giả.
