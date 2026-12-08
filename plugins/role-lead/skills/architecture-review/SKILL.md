---
name: architecture-review
description: Rà thiết kế/kiến trúc: ranh giới module, phụ thuộc, khả năng mở rộng, rủi ro. Dùng trước khi làm tính năng lớn hoặc khi đổi kiến trúc.
---

# architecture-review

## Cần có trước khi bắt đầu

- Đề xuất/thay đổi kiến trúc cần rà và mục tiêu của nó.
- Mã nguồn và tài liệu liên quan; các ADR đã có trong `docs/adr/`.
- Ràng buộc thật của dự án: quy mô, đội ngũ, hạn chót, hạ tầng hiện có.

## Các bước

1. Đọc code và tài liệu liên quan, vẽ lại cấu trúc hiện tại.
2. Đánh giá lựa chọn theo ràng buộc thật của dự án, nêu đánh đổi.
3. Ghi quyết định vào `docs/adr/` (mỗi quyết định một file ADR: bối cảnh, quyết định, hệ quả).

## Mẫu đầu ra

```markdown
# ADR-<số thứ tự>: <quyết định ngắn gọn>

- Trạng thái: <Đề xuất | Chấp nhận | Thay thế bởi ADR-...>
- Ngày: <yyyy-mm-dd>

## Bối cảnh
<vấn đề, ràng buộc thật, cấu trúc hiện tại (module, phụ thuộc)>

## Các lựa chọn đã xét
| Lựa chọn | Ưu | Nhược | Rủi ro |
|---|---|---|---|
| <A> | <...> | <...> | <...> |

## Quyết định
<chọn gì và vì sao, gắn với ràng buộc ở trên>

## Hệ quả
- Tích cực: <...>
- Đánh đổi/nợ kỹ thuật: <...>
- Việc phải làm theo: <...>
- Cách phát hiện nếu quyết định sai: <...>
```

## Kiểm trước khi xong

- [ ] Cấu trúc hiện tại được mô tả từ code đã đọc, không từ phỏng đoán.
- [ ] Có ít nhất hai lựa chọn được so sánh, gồm cả phương án giữ nguyên.
- [ ] Quyết định gắn với ràng buộc thật của dự án (quy mô, đội, thời gian).
- [ ] Mỗi lựa chọn nêu đánh đổi và rủi ro, không chỉ ưu điểm.
- [ ] Hệ quả có cả mặt tiêu cực và việc phải làm tiếp.
- [ ] Mỗi quyết định một tệp trong `docs/adr/`; không sửa code ngoài scope.

## Ví dụ

**Đúng**
~~~
Bối cảnh: 3 dịch vụ cùng ghi vào bảng orders, hay xung đột khoá.
Lựa chọn: (A) giữ nguyên, (B) một dịch vụ sở hữu bảng và các dịch vụ khác gọi API.
Quyết định: B. Đánh đổi: thêm độ trễ một lần gọi mạng; việc theo sau: định nghĩa hợp đồng API.
~~~

**Sai**
~~~
Dùng microservices vì hiện đại và dễ mở rộng.
~~~
Không nêu ràng buộc, lựa chọn thay thế hay đánh đổi; là khẩu hiệu, không phải quyết định.

## Lỗi thường gặp

- Thiết kế cho quy mô tưởng tượng: neo vào số liệu và ràng buộc thật.
- Chỉ trình bày phương án mình thích: ghi cả phương án giữ nguyên.
- Gộp nhiều quyết định vào một ADR: tách mỗi quyết định một tệp.
- Quyết định thuộc quyền người dùng/leader mà tự chốt: ghi 'Đề xuất' và hỏi qua QUESTIONS.md.
