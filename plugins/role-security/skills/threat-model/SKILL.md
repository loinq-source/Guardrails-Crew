---
name: threat-model
description: Phân tích mối đe doạ theo từng thành phần (STRIDE) và ghi báo cáo. Dùng khi có tính năng hoặc kiến trúc mới.
---

# threat-model

## Cần có trước khi bắt đầu

- Mô tả tính năng/kiến trúc cần phân tích và tài liệu thiết kế liên quan.
- Danh sách thành phần, kho dữ liệu, dịch vụ ngoài, người dùng/vai trò.
- Skill `threat-model-template` và `security-policy` (mức độ, phân loại dữ liệu): theo đó nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Đọc `threat-model-template` và `security-policy`.
2. Vẽ ranh giới tin cậy, luồng dữ liệu, tài sản cần bảo vệ.
3. Với mỗi thành phần liệt kê mối đe doạ theo STRIDE, mức độ, biện pháp hiện có, khoảng trống.
4. Ghi báo cáo vào `reports/security/`.

## Mẫu đầu ra

```markdown
## Threat model: <tính năng/hệ thống>

### Phạm vi và tài sản
- Trong phạm vi: <...> | Ngoài phạm vi: <...>
- Tài sản cần bảo vệ: <dữ liệu, tài khoản, khả năng dịch vụ>

### Ranh giới tin cậy và luồng dữ liệu
- <Thành phần A> -> <Thành phần B>: <dữ liệu gì>, qua <giao thức>, ranh giới: <...>

### Mối đe doạ theo STRIDE
| Thành phần | Loại (S/T/R/I/D/E) | Mối đe doạ | Mức | Biện pháp hiện có | Khoảng trống |
|---|---|---|---|---|---|
| <...> | <...> | <...> | <Cao/TB/Thấp> | <...> | <...> |

### Khuyến nghị (ưu tiên)
1. <việc> - người nên nhận: <vai trò> - giảm mối đe doạ: <#>

### Giả định và câu hỏi mở
- <...>
```

## Kiểm trước khi xong

- [ ] Có ranh giới tin cậy và luồng dữ liệu, mỗi luồng nêu dữ liệu và giao thức.
- [ ] Mọi thành phần trong phạm vi đều được xét đủ 6 loại STRIDE (loại nào không áp dụng ghi rõ lý do).
- [ ] Mỗi mối đe doạ có mức độ, biện pháp hiện có và khoảng trống cụ thể.
- [ ] Mức độ dùng thang của `security-policy` nếu có; nếu chưa, ghi rõ đang dùng thang tạm.
- [ ] Khuyến nghị xếp theo ưu tiên và gắn với mối đe doạ cụ thể.
- [ ] Báo cáo ghi trong `reports/security/`; không sửa code, không commit.

## Ví dụ

**Đúng**
~~~
| API tải tệp | I | Tệp của người dùng A đọc được bằng URL đoán được | Cao | Không có | Thiếu kiểm quyền theo chủ tệp |
~~~
Cụ thể, có khoảng trống kiểm chứng được và hướng sửa.

**Sai**
~~~
Hệ thống có thể bị tấn công. Nên tăng cường bảo mật.
~~~
Không nêu thành phần, loại đe doạ, mức độ hay biện pháp; không hành động được.

## Lỗi thường gặp

- Liệt kê mối đe doạ chung chung không gắn với thành phần: mỗi dòng phải nêu thành phần cụ thể.
- Bỏ qua dịch vụ ngoài và tài khoản dịch vụ: vẽ cả chúng vào luồng dữ liệu.
- Tự bịa thang mức độ: dùng thang công ty hoặc nói rõ là tạm.
- Đưa giá trị secret thật vào báo cáo làm ví dụ: chỉ nêu tên và vị trí.
