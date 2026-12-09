---
name: metric-definition
description: Ghi định nghĩa chỉ số thống nhất: công thức, nguồn, bộ lọc, đơn vị, chủ sở hữu. Dùng khi có chỉ số mới hoặc hai nơi tính khác nhau.
---

# metric-definition

## Cần có trước khi bắt đầu

- Tên chỉ số và câu hỏi nghiệp vụ nó trả lời.
- Các nơi đang tính chỉ số này (báo cáo, dashboard, truy vấn) nếu có.
- Bảng/cột nguồn theo skill schema-guide nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.
- Danh sách chỉ số hiện có theo skill metric-definitions nếu đã điền.

## Các bước

1. Mô tả chỉ số bằng lời, rồi công thức chính xác (tử số, mẫu số, bộ lọc, múi giờ, cách xử lý null).
2. Chỉ rõ bảng/cột nguồn và một truy vấn mẫu (có LIMIT).
3. Ghi các định nghĩa trùng hoặc mâu thuẫn đang dùng và đề xuất bản thống nhất; quyết định cuối thuộc leader.
4. Lưu vào `analytics/metrics/<tên-chỉ-số>.md`.

## Mẫu đầu ra

```markdown
# Chỉ số: <tên>

- Mô tả: <một câu bằng lời>
- Chủ sở hữu: <tên hoặc 'chưa có, chờ leader'>
- Đơn vị: <đơn vị>

## Công thức
- Tử số: <...>
- Mẫu số: <... hoặc 'không có'>
- Bộ lọc: <điều kiện loại trừ>
- Múi giờ: <...>
- Xử lý null: <bỏ qua / tính 0 / ...>

## Nguồn
- Bảng/cột: <...>

## Truy vấn mẫu
~~~sql
SELECT <công thức>
FROM <bảng>
WHERE <bộ lọc>
LIMIT 100
~~~

## Định nghĩa đang trùng hoặc mâu thuẫn
| Nơi dùng | Cách tính | Khác biệt |
|---|---|---|

## Đề xuất thống nhất (leader quyết định)
- <đề xuất>
```

## Kiểm trước khi xong

- [ ] Có mô tả bằng lời và công thức chính xác.
- [ ] Tử số, mẫu số, bộ lọc, múi giờ, xử lý null đều được ghi (không có thì ghi 'không có').
- [ ] Có bảng/cột nguồn và truy vấn mẫu kết thúc bằng LIMIT.
- [ ] Các định nghĩa trùng/mâu thuẫn được liệt kê, mỗi nơi một dòng.
- [ ] Phần đề xuất ghi rõ quyết định thuộc leader.
- [ ] Lưu ở analytics/metrics/<tên-chỉ-số>.md.

## Ví dụ

Đúng: "Tỷ lệ huỷ đơn = số đơn có trạng thái 'cancelled' / tổng đơn tạo trong kỳ, múi giờ UTC+7, loại đơn thử nghiệm, đơn lỗi null trạng thái bị bỏ qua." (bảng giả orders_example)

Sai: "Tỷ lệ huỷ đơn là số đơn bị huỷ chia cho số đơn." Không rõ kỳ, múi giờ, loại trừ, nguồn.

## Lỗi thường gặp

- Định nghĩa mơ hồ: ghi cụ thể tử số, mẫu số, bộ lọc.
- Tự quyết bản thống nhất: chỉ đề xuất, leader duyệt.
- Bịa tên bảng/cột: chưa rõ thì ghi QUESTIONS.md.
- Truy vấn mẫu thiếu LIMIT hoặc đụng dữ liệu cá nhân: sửa lại trước khi lưu.
