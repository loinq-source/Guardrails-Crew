---
name: spec-from-meeting
description: Chuyển biên bản họp thành đặc tả: quyết định, yêu cầu, câu hỏi mở, việc phải làm. Dùng khi có biên bản hoặc ghi chú họp cần chốt thành tài liệu.
---

# spec-from-meeting

## Cần có trước khi bắt đầu

- Biên bản/ghi chú họp (đường dẫn hoặc nội dung), ngày họp, danh sách người dự.
- Tên tính-năng để đặt thư mục docs/specs/<tên-tính-năng>/.
- Đặc tả cũ nếu có, để biết quyết định mới có đè lên cái cũ không.

## Các bước

1. Đọc toàn bộ biên bản; tách riêng: quyết định đã chốt, yêu cầu, câu hỏi còn mở, việc có chủ.
2. Chỉ ghi vào đặc tả những gì biên bản nói rõ; chỗ mơ hồ hoặc mâu thuẫn đưa vào mục câu hỏi mở, không tự điền.
3. Mỗi yêu cầu có mã (R1, R2...) và trích dẫn nguồn (người nói, đoạn biên bản) để truy ngược.
4. Lưu vào `docs/specs/<tên-tính-năng>/spec.md`, rồi nhờ subagent `requirement-checker` rà mâu thuẫn và thiếu sót.

## Mẫu đầu ra

```markdown
# Đặc tả: <tên tính năng>

- Nguồn: họp <ngày>, người dự: <danh sách>
- Trạng thái: nháp

## Quyết định đã chốt
- D1: <quyết định> (nguồn: <người>, <đoạn biên bản>)

## Yêu cầu
- R1: <hệ thống phải ...> (nguồn: <người>, <đoạn biên bản>)

## Câu hỏi mở
- Q1: <điểm mơ hồ hoặc mâu thuẫn>; người trả lời: <tên>

## Việc phải làm
| Việc | Chủ | Hạn |
|---|---|---|
| <việc> | <tên> | <ngày hoặc chưa nêu> |
```

## Kiểm trước khi xong

- [ ] Mọi R và D đều có trích dẫn nguồn (người nói, đoạn biên bản).
- [ ] Không có nội dung nào không xuất hiện trong biên bản.
- [ ] Chỗ mơ hồ hoặc mâu thuẫn nằm trong Câu hỏi mở, kèm người trả lời.
- [ ] Mỗi việc có chủ; chưa có chủ/hạn thì ghi 'chưa nêu', không bịa.
- [ ] Mã R, D, Q đánh số liên tục, không trùng.
- [ ] Đã nhờ subagent requirement-checker rà và xử lý các điểm nó nêu.
- [ ] File lưu ở docs/specs/<tên-tính-năng>/spec.md.

## Ví dụ

Đúng: biên bản ghi "An: hạn chế xuất báo cáo tối đa 10.000 dòng" thành R1: Xuất báo cáo tối đa 10.000 dòng (nguồn: An, mục 2). Biên bản không nói quá giới hạn thì làm gì, thế là Q1: Quá 10.000 dòng thì chặn hay cắt?

Sai: viết "R1: Quá 10.000 dòng thì tự chia thành nhiều file." Biên bản không nói điều này, đây là bịa yêu cầu.

## Lỗi thường gặp

- Gộp ý kiến cá nhân thành quyết định: chỉ coi là D khi biên bản ghi rõ đã chốt.
- Bỏ qua mâu thuẫn giữa hai người: ghi cả hai vào Câu hỏi mở.
- Mất truy vết khi viết lại: giữ nguồn ngay cạnh mỗi mục.
- Việc không có chủ bị bỏ rơi: để trống thì phải nêu 'chưa nêu'.
