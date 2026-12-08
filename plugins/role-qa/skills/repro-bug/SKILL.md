---
name: repro-bug
description: Tái hiện lỗi bằng một test thất bại trước khi báo lỗi. Dùng khi nhận báo cáo lỗi cần bằng chứng.
---

# repro-bug

## Cần có trước khi bắt đầu

- Báo cáo lỗi: bước tái hiện, kết quả thực tế, kết quả mong đợi, môi trường/phiên bản.
- Phần code liên quan để đọc (chỉ đọc).
- Dữ liệu giả để tái hiện: theo skill `test-data-rules` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Xác định các bước tái hiện từ báo cáo.
2. Viết test nhỏ nhất làm lỗi hiện ra, xác nhận nó đỏ vì đúng lý do.
3. Ghi vào báo cáo: bước, kết quả thực tế, kết quả mong đợi, tên test.
4. Không sửa code chính; chuyển cho dev.

## Mẫu đầu ra

```markdown
## Báo cáo lỗi: <tiêu đề ngắn>

- Tóm tắt: <một câu>
- Bước tái hiện: 1. <...> 2. <...> 3. <...>
- Kết quả thực tế: <...>
- Kết quả mong đợi: <...>
- Test tái hiện: <tests/...::tên_test>
- Lệnh chạy: <lệnh> -> đỏ, thông báo: <trích ngắn>
- Phạm vi nghi ngờ: <module/hàm, chỉ là giả thuyết>
- Chuyển cho: <dev/role phụ trách>; không sửa code chính
```

## Kiểm trước khi xong

- [ ] Test tái hiện đã chạy và đỏ.
- [ ] Test đỏ vì đúng lý do trong báo cáo, không phải vì lỗi cú pháp hay thiếu dữ liệu.
- [ ] Test nhỏ nhất có thể, một lỗi một test.
- [ ] Bước tái hiện, kết quả thực tế và mong đợi viết đủ, người khác làm theo được.
- [ ] Không sửa code chính, chỉ ghi file test; không đọc `.env*`.
- [ ] Dữ liệu trong báo cáo là dữ liệu giả, không dán secret hay dữ liệu cá nhân thật.

## Ví dụ

**Đúng** (dữ liệu giả):

~~~
Tóm tắt: tổng đơn sai khi áp mã giảm giá 100%
Test: tests/test_order.py::test_total_with_full_discount_is_zero
Thực tế: total = 5 (phí giữ lại). Mong đợi: 0.
Chạy: pytest tests/test_order.py -k full_discount -> đỏ (assert 5 == 0)
Chuyển cho: backend
~~~

**Sai**: mở code sửa luôn dòng tính phí cho test xanh, hoặc báo "đôi khi tổng sai" không kèm bước và test. Lý do: QA không được sửa code chính, và báo cáo mơ hồ không ai tái hiện được.

## Lỗi thường gặp

- Test đỏ vì lý do khác (sai import, thiếu dữ liệu): đọc thông báo lỗi trước khi coi là tái hiện được.
- Gộp nhiều lỗi vào một test: tách để mỗi lỗi có bằng chứng riêng.
- Lỗi không ổn định: chạy nhiều lần, ghi tỉ lệ đỏ và điều kiện, đừng khẳng định chắc chắn.
- Không tái hiện được: ghi rõ đã thử gì và hỏi thêm thông tin, đừng suy đoán nguyên nhân.
