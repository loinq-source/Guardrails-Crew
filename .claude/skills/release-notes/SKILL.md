---
name: release-notes
description: Soạn ghi chú phát hành và cập nhật CHANGELOG từ các PR/commit đã merge. Dùng khi chuẩn bị phát hành.
---

# release-notes

## Cần có trước khi bắt đầu

- Phiên bản phát hành và khoảng thời gian/tag so sánh (từ tag trước đến nay).
- Danh sách PR/commit đã merge: `gh pr list --state merged` và `git log <tag-trước>..HEAD`.
- `CHANGELOG.md` hiện tại để giữ đúng định dạng và thứ tự.

## Các bước

1. Liệt kê PR/commit từ lần phát hành trước (`git log`).
2. Nhóm thành tính năng, sửa lỗi, thay đổi phá vỡ; viết cho người dùng cuối.
3. Cập nhật `CHANGELOG.md`.

## Mẫu đầu ra

```markdown
## [<X.Y.Z>] - <yyyy-mm-dd>

### Thêm mới
- <mô tả theo góc nhìn người dùng> (#<số PR>)

### Thay đổi
- <...> (#<số PR>)

### Sửa lỗi
- <...> (#<số PR>)

### Thay đổi phá vỡ / cần chú ý khi nâng cấp
- <điều gì đổi, người dùng cần làm gì> (#<số PR>)

### Chưa xác nhận (cần người xác nhận)
- <mục không rõ tác động, đã ghi QUESTIONS.md>
```

## Kiểm trước khi xong

- [ ] Mọi mục lấy từ PR/commit đã merge có thật trong khoảng phát hành, kèm số PR.
- [ ] Không có PR nào bị bỏ sót hoặc lặp trong khoảng đã chọn.
- [ ] Thay đổi phá vỡ được tách riêng, nêu rõ người dùng phải làm gì.
- [ ] Mỗi dòng viết theo tác động với người dùng, không chép nguyên tiêu đề commit.
- [ ] Định dạng và thứ tự khớp với `CHANGELOG.md` hiện có; chỉ sửa `CHANGELOG.md`.
- [ ] Không tạo tag, không phát hành, không commit/push; để leader làm.

## Ví dụ

**Đúng**
~~~
### Sửa lỗi
- Sửa lỗi xuất báo cáo trả về tệp rỗng khi danh sách có hơn 1.000 dòng (#123)

### Thay đổi phá vỡ
- Điểm cuối /v1/items đổi tên trường `qty` thành `quantity`; client cần cập nhật (#130)
~~~

**Sai**
~~~
- fix stuff
- refactor foo (WIP)
~~~
Không nói gì với người dùng, không có số PR, lẫn việc nội bộ chưa xong.

## Lỗi thường gặp

- Lấy theo ngày thay vì theo tag/commit: dễ sót hoặc lặp PR; dùng khoảng tag rõ ràng.
- Chép nguyên tiêu đề commit: viết lại theo tác động cho người dùng.
- Giấu thay đổi phá vỡ trong mục chung: tách ra và nêu bước nâng cấp.
- Đoán tác động khi không rõ: đưa vào mục 'chưa xác nhận' và hỏi.
