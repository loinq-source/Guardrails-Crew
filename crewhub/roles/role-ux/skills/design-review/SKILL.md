---
name: design-review
description: So màn hình đã dựng với design system và bản Figma, liệt kê chỗ lệch và lỗi accessibility. Dùng khi review một trang hoặc component trước khi chốt.
---

# design-review

## Cần có trước khi bắt đầu

- Liên kết Figma của màn hình/component và đường dẫn code tương ứng.
- Địa chỉ trang đang chạy nếu có (xem qua trình duyệt).
- Chuẩn design system theo skill company-design-system nếu đã điền, chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Lấy bản thiết kế qua Figma MCP (component, variable, layout) và đọc code của màn hình; xem trang thật qua trình duyệt khi có.
2. So từng phần: màu, font, khoảng cách, component dùng đúng thư viện, trạng thái (hover, focus, lỗi, rỗng), responsive 375/768/1440.
3. Kiểm tra accessibility: tương phản AA, thao tác bàn phím, nhãn aria.
4. Báo cáo theo mức độ, vị trí, lệch gì so với thiết kế, đề xuất; việc sửa logic frontend ghi vào QUESTIONS.md cho role Frontend, không tự sửa.

## Mẫu đầu ra

```markdown
# Review thiết kế: <màn hình/component>

- Figma: <liên kết>
- Code: <đường dẫn>
- Đã xem ở: 375 / 768 / 1440 px

## Chỗ lệch thiết kế
| Mức | Vị trí | Thiết kế | Thực tế | Đề xuất |
|---|---|---|---|---|
| cao/vừa/thấp | <phần tử> | <giá trị> | <giá trị> | <cách sửa> |

## Trạng thái
- [ ] hover  - [ ] focus  - [ ] lỗi  - [ ] rỗng  - [ ] đang tải

## Accessibility
- Tương phản AA: <đạt/không, cặp màu>
- Bàn phím: <thứ tự Tab, focus thấy rõ>
- Nhãn aria: <thiếu ở đâu>

## Việc cho role Frontend
- <chuyển vào QUESTIONS.md>
```

## Kiểm trước khi xong

- [ ] Mỗi lệch có vị trí cụ thể, giá trị thiết kế và giá trị thực tế.
- [ ] Đã đối chiếu cả ba độ rộng 375/768/1440.
- [ ] Đã kiểm hover, focus, lỗi, rỗng.
- [ ] Có kết luận tương phản AA kèm cặp màu cụ thể.
- [ ] Đã thử thao tác bằng bàn phím.
- [ ] Việc sửa logic frontend nằm trong QUESTIONS.md, không tự sửa.
- [ ] Báo cáo lưu trong design/, không sửa file ngoài design/ và frontend/src/styles/.

## Ví dụ

Đúng: | vừa | nút Gửi, form liên hệ | padding 12px (Figma) | 8px (code) | đổi theo token khoảng cách đã có |

Sai: "Nút trông hơi nhỏ, nên chỉnh lại." Không nói giá trị lệch bao nhiêu, ở đâu, dựa vào đâu.

## Lỗi thường gặp

- Nhận xét cảm tính: luôn kèm giá trị thiết kế và giá trị thực tế.
- Chỉ xem một độ rộng: kiểm đủ ba mốc.
- Bỏ trạng thái ít gặp (lỗi, rỗng): lập sẵn danh sách trạng thái.
- Tự sửa code giao diện: ngoài scope, chuyển qua QUESTIONS.md.
