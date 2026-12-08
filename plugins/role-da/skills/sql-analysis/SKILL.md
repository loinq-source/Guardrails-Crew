---
name: sql-analysis
description: Trả lời câu hỏi dữ liệu bằng truy vấn SQL chỉ đọc trên kho dữ liệu, kèm giả định và giới hạn. Dùng khi cần số liệu hoặc điều tra một xu hướng.
---

# sql-analysis

## Cần có trước khi bắt đầu

- Câu hỏi cần trả lời, khoảng thời gian, múi giờ.
- Định nghĩa chỉ số theo skill metric-definitions nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.
- Tên bảng/cột theo skill schema-guide nếu đã điền; chưa có thì khám phá schema qua MCP kho dữ liệu và ghi rõ là suy ra.
- Quyền truy vấn qua MCP kho dữ liệu (chỉ đọc).

## Các bước

1. Làm rõ câu hỏi, khoảng thời gian, định nghĩa chỉ số (đối chiếu `metric-definitions` nếu có); mơ hồ thì ghi QUESTIONS.md.
2. Viết truy vấn đọc thuần qua MCP kho dữ liệu: một câu lệnh, luôn kết thúc bằng LIMIT; không đụng bảng dữ liệu cá nhân chưa ẩn danh.
3. Kiểm tra kết quả: số dòng, null, trùng lặp, so với một nguồn khác nếu có.
4. Lưu truy vấn và kết luận vào `analytics/<chủ-đề>/`, nêu rõ giả định và điều chưa chắc.

## Mẫu đầu ra

```markdown
# Phân tích: <chủ đề>

- Câu hỏi: <...>
- Khoảng thời gian / múi giờ: <...>
- Định nghĩa chỉ số: <liên kết hoặc 'chưa có chuẩn, xem QUESTIONS.md'>

## Truy vấn
~~~sql
SELECT <cột đã tổng hợp>
FROM <bảng>
WHERE <điều kiện>
GROUP BY <...>
LIMIT 100
~~~

## Kiểm tra kết quả
- Số dòng: <n>; null: <...>; trùng lặp: <...>
- Đối chiếu nguồn khác: <có/không, kết quả>

## Kết luận
<một đến ba câu, kèm con số>

## Giả định và giới hạn
- <giả định>
```

## Kiểm trước khi xong

- [ ] Chỉ một câu lệnh đọc (SELECT/WITH), kết thúc bằng LIMIT.
- [ ] Không đụng bảng/cột dữ liệu cá nhân chưa ẩn danh; không đọc data/raw hay thư mục pii.
- [ ] Khoảng thời gian và múi giờ ghi rõ, trùng với câu hỏi.
- [ ] Đã ghi số dòng, null, trùng lặp.
- [ ] Kết luận có con số và khớp với kết quả truy vấn.
- [ ] Giả định và điều chưa chắc nằm trong mục riêng.
- [ ] Lưu trong analytics/<chủ-đề>/.

## Ví dụ

Đúng:
~~~sql
SELECT DATE(created_at) AS ngay, COUNT(*) AS so_don
FROM orders_example
WHERE created_at >= '2025-01-01'
GROUP BY 1
LIMIT 100
~~~

Sai: SELECT * FROM users_example (không LIMIT, lấy cột cá nhân, không tổng hợp); hoặc hai câu lệnh cách nhau dấu chấm phẩy.

## Lỗi thường gặp

- Quên LIMIT hoặc chạy nhiều câu lệnh: hook sẽ chặn, viết lại thành một câu.
- Đếm trùng do join: so số dòng trước và sau join.
- Lệch múi giờ ở ranh giới ngày: ghi rõ múi giờ.
- Kết luận vượt quá dữ liệu: nêu giới hạn, không suy rộng.
