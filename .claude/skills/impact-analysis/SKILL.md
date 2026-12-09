---
name: impact-analysis
description: Đọc code để ước phạm vi ảnh hưởng của một thay đổi yêu cầu: module, API, dữ liệu, test bị chạm. Dùng trước khi ước lượng hoặc chốt thay đổi.
---

# impact-analysis

## Cần có trước khi bắt đầu

- Mô tả thay đổi yêu cầu (trước và sau) và đặc tả/story liên quan.
- Tên khu vực code nghi ngờ (module, API, bảng) nếu biết.
- Câu hỏi cần trả lời: ước lượng, hay quyết định có làm không.

## Các bước

1. Tìm trong code các chỗ liên quan bằng Grep/Glob và `git log`; không sửa code.
2. Liệt kê theo lớp: giao diện, API, dữ liệu/migration, tích hợp ngoài, test, tài liệu.
3. Với mỗi chỗ ghi đường dẫn file, mức ảnh hưởng (thấp/vừa/cao) và độ chắc chắn (đã đọc code / suy đoán).
4. Nêu rủi ro (thay đổi phá vỡ API, dữ liệu cũ) và câu hỏi cho tech lead; lưu vào `docs/specs/<tên>/impact.md`.

## Mẫu đầu ra

```markdown
# Phân tích tác động: <tên thay đổi>

- Thay đổi: <mô tả một câu>
- Cách tìm: <từ khoá Grep, đường dẫn Glob, lệnh git log đã dùng>

## Bảng ảnh hưởng
| Lớp | File | Ảnh hưởng | Mức | Độ chắc chắn |
|---|---|---|---|---|
| Giao diện | <đường dẫn> | <chạm gì> | thấp/vừa/cao | đã đọc code / suy đoán |
| API | | | | |
| Dữ liệu/migration | | | | |
| Tích hợp ngoài | | | | |
| Test | | | | |
| Tài liệu | | | | |

## Rủi ro
- <API bị phá vỡ, dữ liệu cũ...>

## Câu hỏi cho tech lead
- <câu hỏi>
```

## Kiểm trước khi xong

- [ ] Đủ sáu lớp; lớp không bị chạm ghi rõ 'không thấy ảnh hưởng'.
- [ ] Mỗi dòng có đường dẫn file có thật trong repo.
- [ ] Mỗi dòng có mức ảnh hưởng và độ chắc chắn.
- [ ] Dòng 'suy đoán' có câu hỏi đi kèm để xác minh.
- [ ] Có nêu cách tìm (từ khoá, lệnh) để người khác lặp lại.
- [ ] Không sửa code; chỉ ghi vào docs/specs/<tên>/impact.md.

## Ví dụ

Đúng: | API | src/api/orders.py | thêm trường 'note' vào phản hồi, client cũ bỏ qua | thấp | đã đọc code |

Sai: "Chắc chỉ sửa vài chỗ ở backend, khoảng 2 ngày." Không có file, không có mức, không nói đã đọc hay đoán, ước lượng không có căn cứ.

## Lỗi thường gặp

- Chỉ tìm theo một từ khoá: thử thêm tên cũ, tên trong test, tên trong tài liệu.
- Quên test và migration: luôn có dòng riêng cho hai lớp này.
- Trình bày suy đoán như sự thật: đánh dấu độ chắc chắn.
- Dùng lệnh git ngoài xem lịch sử: chỉ log/show/diff/blame; cần hơn thì ghi QUESTIONS.md.
