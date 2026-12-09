---
name: a11y-check
description: Kiểm tra khả năng tiếp cận của trang hoặc component: aria, tương phản, thao tác bàn phím, thứ tự focus. Dùng trước khi mở Pull Request giao diện.
---

# a11y-check

## Cần có trước khi bắt đầu

- Trang hoặc component cần kiểm, và cách mở nó (story, đường dẫn trang).
- Công cụ kiểm tự động sẵn có trong dự án (nếu có) và lệnh chạy lint/test.
- Mức chuẩn cần đạt: WCAG AA; quy tắc riêng của công ty theo skill `company-design-system` nếu đã điền, chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Soát nhãn aria, vai trò, văn bản thay thế của ảnh.
2. Kiểm tra tương phản màu theo WCAG AA.
3. Đi qua toàn bộ chức năng chỉ bằng bàn phím; focus phải thấy rõ và đúng thứ tự.
4. Liệt kê lỗi theo mức độ và sửa trong `frontend/`.

## Mẫu đầu ra

```markdown
## Báo cáo a11y: <trang/component>

| # | Mức | Vị trí | Vấn đề | Cách sửa | Trạng thái |
|---|---|---|---|---|---|
| 1 | <cao|trung bình|thấp> | <tệp:dòng> | <mô tả> | <cách sửa> | <đã sửa|còn lại> |

- Bàn phím: <đi hết chức năng bằng Tab/Enter/Space/Esc: đạt|không, bước lỗi>
- Focus: <thấy rõ, đúng thứ tự: đạt|không>
- Tương phản: <cặp màu, tỉ lệ, đạt AA hay không>
- Aria/ảnh: <nhãn, vai trò, alt>
- Còn lại cần quyết: <không | xem QUESTIONS.md>
```

## Kiểm trước khi xong

- [ ] Mọi ảnh có nội dung đều có văn bản thay thế; ảnh trang trí để alt rỗng.
- [ ] Mọi ô nhập có nhãn gắn đúng; nút chỉ có biểu tượng có tên truy cập.
- [ ] Văn bản thường đạt tỉ lệ tương phản tối thiểu 4.5:1, chữ lớn 3:1.
- [ ] Toàn bộ chức năng thao tác được chỉ bằng bàn phím, không bị kẹt focus.
- [ ] Thứ tự focus khớp thứ tự đọc và focus luôn thấy rõ.
- [ ] Modal/menu đóng được bằng Esc và trả focus về chỗ mở.
- [ ] Lỗi mức cao đã sửa trong `frontend/`; lỗi còn lại ghi trong báo cáo.

## Ví dụ

**Đúng** (dữ liệu giả):

| # | Mức | Vị trí | Vấn đề | Cách sửa | Trạng thái |
|---|---|---|---|---|---|
| 1 | cao | SearchBar.tsx:14 | Nút kính lúp không có tên truy cập | thêm `aria-label="Tìm kiếm"` | đã sửa |
| 2 | trung bình | Badge.tsx:8 | Chữ xám nhạt tỉ lệ 2.8:1 | dùng token màu đậm hơn | còn lại, chờ design |

**Sai**: "Giao diện ổn, chắc không có lỗi a11y." Lý do: không có bước kiểm cụ thể (bàn phím, tương phản) nên không kiểm chứng được.

## Lỗi thường gặp

- Chỉ dựa công cụ tự động: nó không bắt hết lỗi thứ tự focus và bẫy bàn phím, hãy tự đi bằng Tab.
- Thêm `aria-*` bừa bãi: thẻ đúng ngữ nghĩa trước, aria chỉ để bổ sung.
- Chỉ dựa vào màu để báo lỗi: thêm chữ hoặc biểu tượng.
- Sửa màu ngoài token để đạt tương phản: ghi QUESTIONS.md để design quyết thay vì tự đổi.
