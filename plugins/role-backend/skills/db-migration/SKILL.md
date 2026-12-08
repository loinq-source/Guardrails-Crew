---
name: db-migration
description: Tạo migration cơ sở dữ liệu luôn có đường lùi (upgrade và downgrade viết sẵn). Dùng khi đổi schema; chỉ chạy lên phiên bản mới, không chạy lùi.
---

# db-migration

## Cần có trước khi bắt đầu

- Mô tả thay đổi schema: bảng/cột/chỉ mục nào, kiểu dữ liệu, có null không, giá trị mặc định.
- Migration hiện có gần nhất (đọc để nối đúng chuỗi và theo cùng phong cách).
- Việc có phá huỷ dữ liệu hay không (xoá cột/bảng, thu hẹp kiểu): nếu có phải có duyệt của leader.
- Chuẩn đặt tên migration, xử lý dữ liệu lớn: theo skill `backend-conventions` nếu đã điền; chưa có thì ghi rõ chưa có chuẩn vào QUESTIONS.md.

## Các bước

1. Sinh migration bằng `alembic revision`, đặt tên mô tả đúng thay đổi.
2. Viết cả `upgrade` lẫn `downgrade`; thay đổi phá huỷ (xoá cột/bảng) tách thành migration riêng và ghi vào QUESTIONS.md để leader duyệt.
3. Chỉ chạy `alembic upgrade` trên DB dev; không chạy `downgrade`.
4. Thêm test kiểm tra migration chạy được trên DB trống.

## Mẫu đầu ra

```markdown
## Migration: <mô-tả-ngắn-đúng-thay-đổi>

- Tệp: <đường dẫn migration trong backend/>
- Upgrade: <thao tác>
- Downgrade: <thao tác đảo ngược; nếu không đảo ngược được hoàn toàn thì nêu phần mất>
- Phá huỷ dữ liệu: <không | có: tách migration riêng, đã ghi QUESTIONS.md chờ leader>
- Dữ liệu sẵn có: <cột mới có mặc định/cho phép null | cách điền dữ liệu cũ>
- Đã chạy trên DB dev: alembic upgrade -> <kết quả>
- Test: <tên test chạy migration trên DB trống>
- Không chạy: alembic downgrade (bị cấm cho role này)
```

## Kiểm trước khi xong

- [ ] Có cả `upgrade` và `downgrade`, downgrade thật sự đảo ngược upgrade.
- [ ] Tên migration mô tả đúng một thay đổi.
- [ ] Thay đổi phá huỷ (xoá cột/bảng) nằm trong migration riêng và đã ghi QUESTIONS.md.
- [ ] Cột NOT NULL thêm vào bảng có dữ liệu thì có giá trị mặc định hoặc bước điền dữ liệu.
- [ ] Chỉ chạy `alembic upgrade` trên DB dev; không chạy `downgrade`, không đụng DB thật.
- [ ] Có test chạy migration trên DB trống và xanh.
- [ ] Không đọc/ghi `.env*`, không dán chuỗi kết nối vào tệp nào.

## Ví dụ

**Đúng** (ví dụ minh hoạ, theo công cụ của dự án):

~~~python
def upgrade():
    op.add_column("orders", sa.Column("note", sa.Text(), nullable=True))

def downgrade():
    op.drop_column("orders", "note")
~~~

Thêm cột cho phép null: an toàn, không cần duyệt.

**Sai**: một migration vừa đổi tên cột `total` thành `amount` vừa xoá bảng `old_orders`, `downgrade` chỉ ghi `pass`. Lý do: trộn thay đổi phá huỷ, không có đường lùi và dễ mất dữ liệu.

## Lỗi thường gặp

- Để `downgrade` trống hoặc `pass`: luôn viết thật, kể cả khi bạn không chạy nó.
- Thêm cột NOT NULL không mặc định vào bảng đã có dòng: migration sẽ hỏng trên dữ liệu thật.
- Gộp nhiều thay đổi vào một migration: tách ra để dễ lùi và dễ review.
- Muốn thử `alembic downgrade` cho chắc: bị cấm; kiểm bằng test trên DB trống và nhờ leader.
