---
name: index-advisor
description: Đề xuất index dựa trên truy vấn thực tế và schema. Dùng khi thiết kế bảng hoặc xử lý chậm.
---

# index-advisor

## Cần có trước khi bắt đầu

- Danh sách truy vấn thường chạy (từ code, log truy vấn chậm) kèm tần suất ước lượng.
- Schema bảng và index hiện có: theo skill `schema-guide` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.
- Kết nối DB dev chỉ đọc để xem `\d` bảng và `EXPLAIN`.

## Các bước

1. Thu thập truy vấn thường chạy và điều kiện lọc/sắp xếp.
2. Đề xuất index (cột, thứ tự, loại) và ước lượng lợi ích/chi phí ghi.
3. Viết migration tạo index trong `migrations/` (dùng tạo song song khi có thể) kèm đường lùi.

## Mẫu đầu ra

```markdown
## Đề xuất index: <bảng>

- Truy vấn nguồn: <vị trí trong code, tần suất>
- Index hiện có: <danh sách>

| # | Index đề xuất (cột, thứ tự, loại) | Truy vấn hưởng lợi | Lợi ích | Chi phí ghi/dung lượng |
|---|---|---|---|---|
| 1 | <(col_a, col_b) btree> | <...> | <giảm quét ...> | <...> |

### Index nên bỏ/trùng lặp
- <index trùng với tiền tố của index khác | không có>

### Migration (trong migrations/)
- Tệp: <migrations/...> | Tạo song song: <có/không + lý do>
- Đường lùi (downgrade): <DROP INDEX ...>

### Kiểm sau khi áp dụng (leader chạy)
- <EXPLAIN kỳ vọng dùng index mới>
```

## Kiểm trước khi xong

- [ ] Mỗi index gắn với ít nhất một truy vấn cụ thể có thật.
- [ ] Thứ tự cột có lý do (cột lọc bằng so sánh bằng đặt trước, cột sắp xếp/khoảng đặt sau).
- [ ] Đã kiểm không trùng với index hiện có.
- [ ] Nêu chi phí ghi và dung lượng, không chỉ lợi ích.
- [ ] Migration có cả upgrade và đường lùi; ưu tiên tạo song song nếu DB hỗ trợ.
- [ ] Migration chỉ nằm trong `migrations/**`; không chạy migration trên DB.

## Ví dụ

**Đúng**
~~~
Truy vấn: WHERE tenant_id = ? AND status = 'open' ORDER BY created_at DESC (chạy mỗi lần mở trang).
Index: (tenant_id, status, created_at DESC). Index (tenant_id) cũ trở nên thừa, đề xuất bỏ sau.
~~~

**Sai**
~~~
CREATE INDEX ON users (name), (email), (status), (created_at);
~~~
Không gắn truy vấn, không nêu chi phí; bốn index đơn lẻ thường không phục vụ truy vấn nhiều điều kiện.

## Lỗi thường gặp

- Index cho cột độ phân biệt thấp (cờ đúng/sai) đứng một mình: thường không có lợi.
- Quên chi phí ghi trên bảng ghi nhiều: nêu ước lượng.
- Tạo index khoá bảng trên prod: dùng tạo song song và để leader quyết thời điểm áp dụng.
- Quên đường lùi trong migration.
