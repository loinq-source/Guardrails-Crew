---
name: pipeline-check
description: Kiểm tra pipeline dữ liệu: dữ liệu thiếu, trùng, lệch schema, trễ. Dùng sau khi sửa pipeline dbt hoặc khi số liệu bất thường.
---

# pipeline-check

## Cần có trước khi bắt đầu

- Mô hình/pipeline dbt cần kiểm và target dev (không dùng prod).
- Triệu chứng: số liệu nào bất thường, từ khi nào, so với kỳ vọng nào.
- Định nghĩa chỉ số: theo skill `metric-definitions` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Chạy `dbt test` và `dbt compile` với target dev.
2. Kiểm tra số dòng, khoá trùng, giá trị rỗng bất thường giữa các tầng.
3. Đọc `metric-definitions` để đối chiếu định nghĩa chỉ số.
4. Báo cáo chỗ thiếu/lệch và sửa trong `dbt/`.

## Mẫu đầu ra

```markdown
## Kiểm pipeline: <tên pipeline/mô hình>

- Target: <dev> | Lệnh: `dbt compile`, `dbt test`
- Kết quả test: <n đạt / n lỗi>

### Đối soát giữa các tầng
| Tầng | Số dòng | Khoá trùng | Giá trị rỗng bất thường | Ghi chú |
|---|---|---|---|---|
| <nguồn> | <n> | <n> | <cột: n> | <...> |
| <mô hình đích> | <n> | <n> | <cột: n> | <...> |

### Vấn đề
| Mức | Mô hình/cột | Loại (thiếu/trùng/lệch schema/trễ) | Nguyên nhân nghi ngờ | Cách sửa |
|---|---|---|---|---|

### Đối chiếu định nghĩa chỉ số
- <chỉ số>: định nghĩa <khớp/lệch>, căn cứ <...>

### Đã sửa trong dbt/
- <tệp, thay đổi>
```

## Kiểm trước khi xong

- [ ] Chỉ chạy với target dev; lệnh nào cũng chỉ trên DB dev.
- [ ] `dbt compile` và `dbt test` đã chạy, kết quả ghi đủ số đạt/lỗi.
- [ ] Có đối soát số dòng giữa ít nhất hai tầng liền kề.
- [ ] Có kiểm khoá trùng và giá trị rỗng ở cột khoá/chỉ số.
- [ ] Mỗi vấn đề nêu mô hình/cột cụ thể và nguyên nhân nghi ngờ.
- [ ] Chỉ sửa trong `dbt/**`; không DDL/DML ngoài việc dbt tạo trong target dev.

## Ví dụ

**Đúng**
~~~
stg_orders: 10.000 dòng; fct_orders: 10.350 dòng (+350).
Nguyên nhân nghi: join với dim_customer bị nhân dòng do customer_id trùng (12 khoá).
Sửa: dbt/models/dim_customer.sql, bỏ trùng theo updated_at mới nhất; thêm test unique.
~~~

**Sai**
~~~
Số liệu lệch, chắc do dữ liệu nguồn. Đã chạy dbt run trên prod để làm mới.
~~~
Đổ lỗi không bằng chứng và chạm prod, vi phạm quy tắc role.

## Lỗi thường gặp

- Chạy `dbt run` mà quên kiểm target: xem `profiles` trỏ dev trước khi chạy.
- Chỉ nhìn test đạt mà không đối soát số dòng: test không bắt hết việc nhân dòng.
- So sánh số liệu khác múi giờ hoặc khác kỳ: thống nhất trước.
- Tự đổi định nghĩa chỉ số cho khớp số: chỉ báo lệch và ghi QUESTIONS.md.
