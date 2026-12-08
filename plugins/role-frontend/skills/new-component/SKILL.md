---
name: new-component
description: Tạo component giao diện kèm story và test theo design system của công ty. Dùng khi cần thêm hoặc tách một component.
---

# new-component

## Cần có trước khi bắt đầu

- Yêu cầu: component làm gì, nhận prop nào, có những trạng thái nào (mặc định, tải, lỗi, rỗng, vô hiệu).
- Component/token có sẵn trong `frontend/` có thể dùng lại hoặc ghép.
- Quy tắc giao diện: theo skill `company-design-system` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.
- Quy ước code, đặt tên, cấu trúc thư mục: theo skill `frontend-conventions` nếu đã điền; chưa có thì ghi QUESTIONS.md.

## Các bước

1. Đọc `company-design-system` và `frontend-conventions`.
2. Dùng component và token có sẵn trước khi viết mới.
3. Viết component, story và test (render, tương tác chính, trạng thái lỗi/rỗng).
4. Chạy `/role-frontend:a11y-check` rồi `/verify`.

## Mẫu đầu ra

```markdown
## Component: <TênComponent>

- Vị trí: <frontend/đường-dẫn>
- Prop: <tên: kiểu, bắt buộc/tuỳ chọn, mặc định>
- Trạng thái xử lý: <mặc định | tải | lỗi | rỗng | vô hiệu>
- Tái dùng: <component/token đã dùng>; viết mới vì: <lý do>
- Story: <tên các story>
- Test: <render, tương tác chính, lỗi/rỗng>
- A11y: <kết quả /role-frontend:a11y-check>
- Đã chạy: <lint>, <test> -> <kết quả>
```

## Kiểm trước khi xong

- [ ] Đã tìm và dùng lại component/token có sẵn trước khi viết mới.
- [ ] Màu, khoảng cách, cỡ chữ lấy từ token; không viết cứng giá trị khi đã có token.
- [ ] Có story cho trạng thái mặc định và ít nhất lỗi/rỗng.
- [ ] Có test cho render, tương tác chính và trạng thái lỗi/rỗng.
- [ ] Đã chạy `/role-frontend:a11y-check` và không còn lỗi mức cao.
- [ ] Không thêm thư viện mới (lệnh cài gói bị chặn); cần thì ghi QUESTIONS.md.
- [ ] Lint và test liên quan xanh; đã chạy `/verify`.

## Ví dụ

**Đúng** (ví dụ minh hoạ, theo framework của dự án):

~~~tsx
export function EmptyState({ title, action }: { title: string; action?: ReactNode }) {
  return (
    <section aria-live="polite">
      <h2>{title}</h2>
      {action}
    </section>
  );
}
~~~

Story: `Default`, `WithAction`. Test: hiển thị tiêu đề; có nút khi truyền `action`.

**Sai**: nút `<div onClick>` màu `#3a7bd5` viết cứng, không story, test chỉ "render không lỗi". Lý do: không focus được bằng bàn phím, lệch design system, test không kiểm hành vi.

## Lỗi thường gặp

- Viết mới thứ đã có sẵn: tìm trong thư mục component trước.
- Chỉ làm trạng thái đẹp: quên trạng thái tải, lỗi, rỗng.
- Dùng thẻ không đúng ngữ nghĩa (div làm nút): dùng đúng thẻ để có bàn phím và aria miễn phí.
- Thêm thư viện để làm nhanh: bị chặn và cần duyệt, ghi QUESTIONS.md.
