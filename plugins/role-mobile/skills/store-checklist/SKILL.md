---
name: store-checklist
description: Rà điều kiện đưa app lên App Store và Google Play: quyền, nội dung mô tả, ảnh, chính sách dữ liệu. Dùng trước khi leader phát hành.
---

# store-checklist

## Cần có trước khi bắt đầu

- Manifest/Info.plist hiện tại và danh sách tính năng thực tế của app (đọc từ `mobile/`).
- Tài liệu nội dung store nếu có trong repo: mô tả, ảnh chụp màn hình, chính sách dữ liệu, phân loại độ tuổi.
- Quy trình và yêu cầu phát hành của công ty: theo skill `mobile-release-process` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Đối chiếu quyền khai báo trong manifest/Info.plist với tính năng thực tế.
2. Kiểm tra bản mô tả, ảnh chụp màn hình, phân loại độ tuổi, chính sách dữ liệu.
3. Liệt kê chỗ thiếu thành checklist trong báo cáo; không tự phát hành.

## Mẫu đầu ra

```markdown
## Checklist store: <app> <version>

| Mục | Đạt? | Bằng chứng/tệp | Việc cần làm |
|---|---|---|---|
| Quyền khớp tính năng | <đạt|thiếu|thừa> | <manifest/Info.plist> | <...> |
| Mô tả và từ khoá | <...> | <tệp> | <...> |
| Ảnh chụp màn hình | <...> | <tệp> | <...> |
| Chính sách dữ liệu | <...> | <tệp/liên kết> | <...> |
| Phân loại độ tuổi | <...> | <...> | <...> |

- Chỗ thiếu cần leader/chủ sản phẩm: <danh sách, đã ghi QUESTIONS.md>
- Không tự phát hành; việc phát hành do leader.
```

## Kiểm trước khi xong

- [ ] Mỗi quyền khai báo đều có tính năng dùng nó; không có quyền thừa.
- [ ] Mỗi tính năng cần quyền đều có khai báo và chuỗi giải thích lý do xin quyền.
- [ ] Có mô tả, ảnh chụp màn hình, chính sách dữ liệu cho cả hai store, hoặc đã nêu rõ mục nào thiếu.
- [ ] Phần khai báo dữ liệu thu thập khớp với những gì code thật sự thu thập.
- [ ] Mọi chỗ thiếu có trong QUESTIONS.md với người cần quyết.
- [ ] Chỉ đọc `mobile/**` và tài liệu; không đọc khoá ký, không chạy lệnh phát hành.

## Ví dụ

**Đúng** (dữ liệu giả):

| Mục | Đạt? | Bằng chứng | Việc cần làm |
|---|---|---|---|
| Quyền khớp tính năng | thừa | AndroidManifest: `READ_CONTACTS`, không có code dùng | bỏ quyền hoặc giải thích; hỏi leader |
| Chính sách dữ liệu | thiếu | không có tệp/liên kết | ghi QUESTIONS.md cho chủ sản phẩm |

**Sai**: ghi "Đạt hết" chỉ vì app build được, không đối chiếu manifest với code. Lý do: store có thể từ chối vì quyền thừa hoặc khai báo dữ liệu sai.

## Lỗi thường gặp

- Chỉ nhìn manifest mà không dò code thực dùng quyền: đối chiếu cả hai chiều.
- Quên chuỗi giải thích lý do xin quyền (iOS bắt buộc).
- Tự soạn nội dung chính sách dữ liệu: đây là việc pháp lý, chỉ nêu chỗ thiếu và hỏi người phụ trách.
- Biến checklist thành lệnh phát hành: role này chỉ rà soát, không phát hành.
