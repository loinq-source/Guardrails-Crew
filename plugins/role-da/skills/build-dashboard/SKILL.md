---
name: build-dashboard
description: Dựng dashboard HTML tự chứa (biểu đồ, bộ lọc, bảng) từ kết quả truy vấn đã chốt. Dùng khi cần chia sẻ số liệu cho người khác xem.
---

# build-dashboard

## Cần có trước khi bắt đầu

- Kết quả truy vấn đã chốt và đã kiểm (tệp trong analytics/ hoặc bảng đã tổng hợp).
- Người xem và câu hỏi họ cần trả lời.
- Định nghĩa chỉ số theo skill metric-definitions nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Chỉ dùng dữ liệu đã được truy vấn và kiểm tra; không hardcode số bịa.
2. Mỗi biểu đồ có tiêu đề nói điều nó cho thấy, đơn vị, khoảng thời gian; chọn loại biểu đồ hợp kiểu dữ liệu.
3. Dữ liệu nhúng chỉ gồm số đã tổng hợp, không có dòng cá nhân.
4. Lưu vào `analytics/dashboards/<tên>.html`, rồi nhờ subagent `metric-checker` kiểm lại số.

## Mẫu đầu ra

```markdown
# Kế hoạch dashboard: <tên>

- Người xem / câu hỏi: <...>
- Nguồn số liệu: <truy vấn, ngày chạy>
- Tệp: analytics/dashboards/<tên>.html

| Khối | Tiêu đề (điều nó cho thấy) | Loại | Đơn vị | Khoảng thời gian | Nguồn |
|---|---|---|---|---|---|
| <KPI/biểu đồ/bảng> | <câu khẳng định> | đường/cột/bảng | <đơn vị> | <từ - đến> | <truy vấn> |

## Bộ lọc
- <tên lọc>: <các giá trị>

## Dữ liệu nhúng
Chỉ số đã tổng hợp theo <chiều>, không có dòng cá nhân.
```

## Kiểm trước khi xong

- [ ] Mọi con số trong HTML lấy từ kết quả truy vấn đã chốt, không bịa.
- [ ] Mỗi biểu đồ có tiêu đề nói điều nó cho thấy, đơn vị và khoảng thời gian.
- [ ] Loại biểu đồ hợp dữ liệu (xu hướng dùng đường, so sánh dùng cột).
- [ ] Dữ liệu nhúng chỉ gồm số đã tổng hợp; không có id/tên/liên hệ cá nhân.
- [ ] Tệp tự chứa, mở bằng trình duyệt không cần máy chủ hay kết nối ngoài.
- [ ] Lưu ở analytics/dashboards/<tên>.html.
- [ ] Đã nhờ subagent metric-checker kiểm lại số.

## Ví dụ

Đúng: tiêu đề "Số đơn theo ngày giảm sau 15/03", biểu đồ đường, đơn vị: đơn, khoảng: 01/03 - 31/03, dữ liệu 31 điểm đã tổng hợp.

Sai: tiêu đề "Biểu đồ 1", dữ liệu nhúng có cột user_123, user_124 (dòng cá nhân), con số gõ tay chưa khớp truy vấn.

## Lỗi thường gặp

- Nhúng dữ liệu thô cho tiện: tổng hợp trước khi nhúng.
- Tiêu đề chỉ gọi tên: viết thành câu nêu điều cần thấy.
- Biểu đồ tròn cho nhiều nhóm: dùng cột.
- Gõ tay số liệu: sinh từ kết quả truy vấn rồi mới kiểm lại.
