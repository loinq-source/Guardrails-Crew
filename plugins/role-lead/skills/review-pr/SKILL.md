---
name: review-pr
description: Review Pull Request đối chiếu checklist của team: đúng yêu cầu, test, bảo mật, tương thích API, phong cách. Dùng khi có PR cần review.
---

# review-pr

## Cần có trước khi bắt đầu

- Số hoặc đường dẫn PR cần review.
- Mô tả PR, diff (`gh pr view`, `gh pr diff`) và kết quả CI (`gh pr checks`).
- Checklist review của team (nếu có trong repo); chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Đọc mô tả PR, diff và kết quả CI qua `gh pr view/diff/checks`.
2. Đối chiếu từng mục checklist của team; ghi nhận xét theo mức độ, vị trí, vấn đề, cách sửa.
3. Chỉ viết nhận xét (`gh pr comment`/`review --comment`); không approve, không merge, người bấm merge là leader.

## Mẫu đầu ra

```markdown
## Review PR #<số>: <tiêu đề>

- Tóm tắt thay đổi: <1-2 câu> | CI: <đạt | lỗi ...>
- Khớp yêu cầu/task: <có | thiếu ...>

### Nhận xét
| Mức | Vị trí | Vấn đề | Cách sửa |
|---|---|---|---|
| <Chặn/Nên sửa/Gợi ý> | <file:dòng> | <mô tả> | <đề xuất> |

### Đối chiếu checklist
- Đúng yêu cầu: <đạt/chưa>
- Có test cho hành vi mới: <đạt/chưa>
- Bảo mật (đầu vào, quyền, secret): <đạt/chưa>
- Tương thích API/dữ liệu: <đạt/chưa>
- Phong cách, dễ đọc: <đạt/chưa>

### Kết luận (khuyến nghị, không phải quyết định)
<Đề nghị sửa trước khi merge | Không thấy vấn đề chặn>; người duyệt và merge: leader.
```

## Kiểm trước khi xong

- [ ] Đã đọc mô tả, diff đầy đủ và trạng thái CI, không chỉ lướt tiêu đề.
- [ ] Mỗi nhận xét có mức độ, vị trí file:dòng, vấn đề và cách sửa.
- [ ] Đã đối chiếu từng mục checklist của team, mục nào chưa kiểm được thì nói rõ.
- [ ] Nhận xét đăng bằng `gh pr comment` hoặc `gh pr review --comment`.
- [ ] Không dùng approve, request-changes hay merge; kết luận ghi là khuyến nghị.
- [ ] Có xét test cho hành vi mới và thay đổi phá vỡ API/dữ liệu.

## Ví dụ

**Đúng**
~~~
Mức: Chặn | src/api/orders.py:88 | Truy vấn ghép chuỗi từ tham số `status`, có nguy cơ SQL injection | Dùng tham số hoá (placeholder).
~~~

**Sai**
~~~
LGTM, đã approve và merge.
~~~
Review không có căn cứ, và approve/merge không thuộc quyền của role này.

## Lỗi thường gặp

- Nhận xét mơ hồ kiểu 'code chưa đẹp': nêu vị trí và đề xuất cụ thể.
- Chỉ xét diff mà bỏ qua file không đổi bị ảnh hưởng (nơi gọi hàm đã đổi chữ ký).
- Trộn sở thích phong cách với lỗi thật: đánh dấu mức Gợi ý để không chặn nhầm.
- Quên kiểm CI đỏ do lỗi liên quan thay đổi.
