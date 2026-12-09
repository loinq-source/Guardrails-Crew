---
name: query-review
description: Đọc kế hoạch thực thi (EXPLAIN) của truy vấn và đề xuất sửa. Dùng khi truy vấn chậm hoặc trước khi đưa truy vấn mới vào code.
---

# query-review

## Cần có trước khi bắt đầu

- Câu truy vấn cần rà và nơi nó chạy (tệp code, báo cáo, migration).
- Kết nối DB dev bằng tài khoản chỉ đọc; không dùng prod.
- Kích thước bảng liên quan (ước lượng) và triệu chứng (chậm bao lâu, tần suất).
- Schema: theo skill `schema-guide` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Chạy `EXPLAIN` (không `ANALYZE` trên bảng lớn) trên DB dev, chỉ đọc.
2. Tìm quét toàn bảng, join thiếu index, sắp xếp lớn.
3. Đề xuất viết lại truy vấn hoặc thêm index, kèm cái giá phải trả.
4. Đọc `schema-guide` trước khi đề xuất.

## Mẫu đầu ra

```markdown
## Rà truy vấn: <tên/vị trí>

~~~sql
<câu truy vấn>
~~~

- Môi trường: <DB dev, tài khoản chỉ đọc> | Kích thước bảng: <ước lượng>
- Lệnh: `EXPLAIN` <không ANALYZE vì bảng lớn | ANALYZE trên bảng nhỏ>

### Quan sát từ kế hoạch
| Nút kế hoạch | Vấn đề | Ảnh hưởng |
|---|---|---|
| <Seq Scan trên ...> | <quét toàn bảng/sắp xếp lớn/join thiếu index> | <...> |

### Đề xuất
1. Viết lại: <truy vấn mới>
2. Index (nếu cần): <cột, thứ tự> - chi phí: <ghi chậm hơn, dung lượng>

### Chưa kiểm chứng được
- <điều gì cần chạy thật trên dữ liệu đủ lớn>
```

## Kiểm trước khi xong

- [ ] Chỉ chạy `EXPLAIN` hoặc SELECT trên DB dev; không có DDL/DML.
- [ ] Không dùng `EXPLAIN ANALYZE` trên bảng lớn (nó chạy thật câu lệnh).
- [ ] Mỗi vấn đề nêu nút kế hoạch cụ thể, không nhận xét chung.
- [ ] Đề xuất nào cũng kèm cái giá phải trả (ghi chậm, dung lượng, đổi hành vi).
- [ ] Truy vấn viết lại cho kết quả tương đương, nêu cách kiểm.
- [ ] Tách rõ phần đã kiểm bằng kế hoạch và phần chỉ là suy đoán.

## Ví dụ

**Đúng**
~~~
Seq Scan trên orders (khoảng 2 triệu dòng) vì lọc theo customer_id không có index.
Đề xuất: index (customer_id, created_at). Giá phải trả: chậm hơn khi ghi, thêm dung lượng.
~~~

**Sai**
~~~
Truy vấn chậm, nên thêm index vào mọi cột trong WHERE.
~~~
Không dựa trên kế hoạch, bỏ qua chi phí ghi, index thừa làm hại hơn lợi.

## Lỗi thường gặp

- ANALYZE trên bảng lớn hoặc câu lệnh ghi: có thể chạy thật; dùng EXPLAIN thường.
- Kết luận từ DB dev ít dữ liệu: kế hoạch có thể khác prod; ghi rõ giới hạn này.
- Đề xuất index mà không nói thứ tự cột và lý do.
- Tự chạy câu sửa dữ liệu: không làm; chỉ đề xuất trong báo cáo hoặc migration.
