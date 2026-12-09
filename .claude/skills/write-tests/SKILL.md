---
name: write-tests
description: Viết test cho code hiện có: trường hợp thường, biên và lỗi. Dùng khi cần bổ sung độ phủ cho một module.
---

# write-tests

## Cần có trước khi bắt đầu

- Module/hàm cần phủ test và hành vi mong đợi (từ mô tả, tài liệu, code hiện có).
- Cách chạy test của dự án (pytest hoặc vitest) và vị trí đặt test.
- Chiến lược và quy tắc dữ liệu: theo skill `test-strategy` và `test-data-rules` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Đọc `test-strategy` và `test-data-rules`.
2. Liệt kê hành vi cần kiểm: thường, biên (rỗng, lớn nhất, nhỏ nhất, trùng), lỗi (đầu vào sai, phụ thuộc hỏng).
3. Viết test độc lập, dữ liệu giả theo quy tắc, không gọi dịch vụ thật.
4. Chạy test; test đỏ vì lỗi code chính thì ghi báo cáo lỗi, không sửa code chính.

## Mẫu đầu ra

```markdown
## Bổ sung test: <module>

| Nhóm | Trường hợp | Tên test |
|---|---|---|
| Thường | <...> | <test_...> |
| Biên | <rỗng | nhỏ nhất | lớn nhất | trùng> | <test_...> |
| Lỗi | <đầu vào sai | phụ thuộc hỏng> | <test_...> |

- Tệp test: <tests/...>
- Dữ liệu giả dùng: <mô tả, theo test-data-rules nếu đã điền>
- Kết quả chạy: <lệnh> -> <x xanh, y đỏ>
- Test đỏ do lỗi code chính: <không | tên test, mô tả lỗi; đã báo, không sửa code chính>
```

## Kiểm trước khi xong

- [ ] Chỉ tạo/sửa file test trong vùng cho phép (`tests/`, `e2e/`, `*.test.*`, `test_*.py`...).
- [ ] Có đủ ba nhóm: thường, biên, lỗi.
- [ ] Mỗi test độc lập, chạy riêng và chạy thứ tự khác vẫn đúng.
- [ ] Dữ liệu là dữ liệu giả; không gọi dịch vụ thật, không đọc `.env*`.
- [ ] Mỗi test kiểm một hành vi và có khẳng định cụ thể (không chỉ 'không lỗi').
- [ ] Đã chạy test và ghi kết quả; test đỏ vì code chính đã được báo cáo, không bị bỏ qua hoặc xoá.

## Ví dụ

**Đúng** (ví dụ minh hoạ, theo framework của dự án):

~~~python
def test_discount_zero_quantity_returns_zero():
    assert calc_discount(price=100, quantity=0) == 0

def test_discount_negative_price_raises():
    with pytest.raises(ValueError):
        calc_discount(price=-1, quantity=2)
~~~

**Sai**: `assert calc_discount(100, 2) is not None`, hoặc đánh dấu `skip` cho test đang đỏ. Lý do: khẳng định quá lỏng không bắt được lỗi, và skip che giấu lỗi thật.

## Lỗi thường gặp

- Sửa code chính cho test xanh: role này chỉ ghi file test, hãy báo lỗi cho dev.
- Test phụ thuộc thứ tự hoặc dữ liệu từ test khác: tạo dữ liệu riêng cho từng test.
- Khẳng định lỏng hoặc sao chép logic code vào test: nêu kết quả mong đợi cụ thể.
- Làm test xanh bằng skip/xoá: giữ nguyên đỏ và báo cáo.
- Dùng dữ liệu thật hoặc gọi dịch vụ thật: chỉ dùng dữ liệu giả.
