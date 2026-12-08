---
name: write-user-story
description: Viết user story kèm tiêu chí chấp nhận dạng Given/When/Then vào docs/specs/. Dùng khi có yêu cầu mới cần biến thành việc làm được.
---

# write-user-story

## Cần có trước khi bắt đầu

- Yêu cầu gốc (ticket, tin nhắn, ghi chú) và người đề xuất.
- Vai trò người dùng, mục tiêu, giá trị mang lại; thiếu một trong ba thì ghi QUESTIONS.md.
- Quy tắc nghiệp vụ, giới hạn đã biết; mẫu story/định nghĩa hoàn thành theo skill story-template và definition-of-done nếu đã điền, chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Xác định người dùng, mục tiêu và giá trị; hỏi lại nếu một trong ba chưa rõ (ghi câu hỏi vào QUESTIONS.md, không đoán).
2. Viết story dạng: Là <vai trò>, tôi muốn <việc>, để <lợi ích>.
3. Viết tiêu chí chấp nhận dạng Given/When/Then: ít nhất một luồng chính, một trường hợp biên, một trường hợp lỗi.
4. Ghi rõ ngoài phạm vi và phụ thuộc đã biết; mỗi story đủ nhỏ để hoàn thành trong một Pull Request.
5. Lưu vào `docs/specs/<tên-tính-năng>/<tên-story>.md`; nếu cần tạo ticket Jira/Linear thì chỉ tạo qua MCP, không sửa ticket của người khác.

## Mẫu đầu ra

```markdown
# <Tên story>

- Tính năng: <tên-tính-năng>
- Nguồn yêu cầu: <ticket/người đề xuất>

## Story
Là <vai trò>, tôi muốn <việc>, để <lợi ích>.

## Tiêu chí chấp nhận
1. Luồng chính
   - Given <bối cảnh>
   - When <hành động>
   - Then <kết quả quan sát được>
2. Trường hợp biên: Given <...> When <...> Then <...>
3. Trường hợp lỗi: Given <...> When <...> Then <...>

## Ngoài phạm vi
- <việc không làm trong story này>

## Phụ thuộc
- <story/API/quyết định cần có trước>

## Câu hỏi mở
- <câu hỏi, người cần trả lời>
```

## Kiểm trước khi xong

- [ ] Story đủ ba vế: vai trò, việc, lợi ích.
- [ ] Có đủ ba loại tiêu chí: luồng chính, biên, lỗi.
- [ ] Mỗi Then là kết quả quan sát/kiểm được, không có từ mơ hồ như 'nhanh', 'thân thiện'.
- [ ] Có mục Ngoài phạm vi và Phụ thuộc (ghi 'không có' nếu trống).
- [ ] Đủ nhỏ để xong trong một Pull Request; nếu không thì đã tách story.
- [ ] File nằm ở docs/specs/<tên-tính-năng>/<tên-story>.md.
- [ ] Chỗ chưa rõ nằm trong Câu hỏi mở/QUESTIONS.md, không bị đoán.

## Ví dụ

Đúng:

Là khách đã đăng nhập, tôi muốn đổi mật khẩu, để giữ tài khoản an toàn.
- Given tôi ở trang Hồ sơ, When nhập mật khẩu cũ đúng và mật khẩu mới hợp lệ, Then hệ thống báo thành công và các phiên khác bị đăng xuất.
- Given mật khẩu cũ sai, When bấm Lưu, Then hiện lỗi dưới ô mật khẩu cũ và không đổi gì.

Sai: "Là người dùng, tôi muốn đổi mật khẩu dễ dàng." Thiếu lợi ích, "dễ dàng" không kiểm được, không có tiêu chí lỗi.

## Lỗi thường gặp

- Story to như epic: tách theo luồng, mỗi story một Pull Request.
- Viết cách làm (dùng bảng nào, gọi API gì) thay vì hành vi: chuyển sang ghi chú cho dev.
- Chỉ có luồng thành công: luôn thêm ít nhất một biên và một lỗi.
- Tự điền chỗ trống: ghi vào Câu hỏi mở thay vì đoán.
