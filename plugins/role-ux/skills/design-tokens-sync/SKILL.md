---
name: design-tokens-sync
description: Đưa biến Figma thành token trong frontend/src/styles/ và giữ hai bên khớp. Dùng khi designer đổi màu, font, khoảng cách trên Figma.
---

# design-tokens-sync

## Cần có trước khi bắt đầu

- Variable Figma (đọc qua Figma MCP) và liên kết file Figma.
- File token hiện có trong frontend/src/styles/ (JSON $value/$type hoặc biến CSS).
- Quy ước đặt tên token theo skill company-design-system nếu đã điền, chưa có thì giữ cách đặt tên hiện có và ghi QUESTIONS.md.

## Các bước

1. Đọc variable từ Figma MCP và file token hiện có trong `frontend/src/styles/`.
2. Lập bảng khác biệt: thêm, đổi giá trị, xoá; thay đổi xoá/đổi tên token đang dùng phải ghi vào QUESTIONS.md để leader duyệt.
3. Sửa file token (JSON dạng $value/$type hoặc biến CSS); hook token-validate chạy sau mỗi lần lưu, còn lỗi thì sửa tiếp.
4. Không sửa file ngoài thư mục style; ghi tóm tắt thay đổi token vào `design/tokens-changelog.md`.

## Mẫu đầu ra

```markdown
# Thay đổi token <ngày>

Nguồn: <liên kết Figma>

## Bảng khác biệt
| Hành động | Token | Giá trị cũ | Giá trị mới |
|---|---|---|---|
| thêm | <tên> | - | <giá trị> |
| đổi giá trị | <tên> | <cũ> | <mới> |
| xoá/đổi tên | <tên> | <cũ> | <mới> |

## Cần leader duyệt (đã ghi QUESTIONS.md)
- <token xoá/đổi tên đang được dùng ở: đường dẫn>

## Ví dụ token
~~~json
{ "<nhóm>": { "<tên>": { "$value": "<giá trị>", "$type": "<kiểu>" } } }
~~~
```

## Kiểm trước khi xong

- [ ] Mỗi token thay đổi có đúng một dòng trong bảng khác biệt.
- [ ] Token xoá/đổi tên đã Grep nơi dùng và ghi QUESTIONS.md để leader duyệt.
- [ ] File token vẫn đúng định dạng, không trùng tên (hook token-validate không báo lỗi).
- [ ] Tham chiếu giữa token trỏ tới token có tồn tại.
- [ ] Chỉ sửa trong frontend/src/styles/ và design/.
- [ ] Đã thêm tóm tắt vào design/tokens-changelog.md.

## Ví dụ

Đúng: đổi "color.brand.primary" từ <giá trị cũ> sang <giá trị mới>, ghi dòng 'đổi giá trị' vào changelog, không đụng tên token.

Sai: đổi tên "color.brand.primary" thành "color.main" cho gọn mà không kiểm chỗ dùng. Code đang tham chiếu tên cũ sẽ vỡ; việc này phải qua leader.

## Lỗi thường gặp

- Đổi tên/xoá token đang dùng: Grep chỗ dùng trước, ghi QUESTIONS.md.
- Sửa tay giá trị lệch Figma: Figma là nguồn, đồng bộ theo Figma.
- Bỏ qua lỗi hook token-validate: sửa tới khi hết lỗi.
- Quên changelog: mỗi lần đồng bộ đều ghi.
