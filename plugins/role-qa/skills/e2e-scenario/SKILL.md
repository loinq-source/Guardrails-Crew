---
name: e2e-scenario
description: Dựng kịch bản kiểm thử end-to-end từ user story. Dùng khi có story mới cần kiểm thử luồng đầy đủ.
---

# e2e-scenario

## Cần có trước khi bắt đầu

- User story và tiêu chí chấp nhận.
- Cách chạy ứng dụng ở môi trường test và địa chỉ truy cập (không dùng môi trường thật).
- Cấu hình Playwright hiện có trong `e2e/` và các kịch bản mẫu.
- Chiến lược và dữ liệu: theo skill `test-strategy` và `test-data-rules` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Chia story thành luồng chính và luồng rẽ nhánh.
2. Viết kịch bản Given/When/Then rồi cài đặt trong `e2e/` bằng Playwright.
3. Dùng dữ liệu giả theo `test-data-rules`; mỗi kịch bản tự dọn dữ liệu.
4. Chạy kịch bản, ghi kết quả.

## Mẫu đầu ra

```markdown
## Kịch bản e2e: <tên story>

Story: <Là <vai trò>, tôi muốn <việc> để <lợi ích>>

### Luồng chính
- Given <điều kiện, dữ liệu giả>
- When <hành động người dùng>
- Then <kết quả quan sát được>

### Luồng rẽ nhánh
- <tình huống: dữ liệu sai | mất quyền | rỗng> -> <kết quả mong đợi>

- Tệp: <e2e/...spec.ts>
- Dữ liệu: <dữ liệu giả, tạo và tự dọn sau mỗi kịch bản>
- Kết quả chạy: <npx playwright test ...> -> <x đạt, y lỗi>
```

## Kiểm trước khi xong

- [ ] Mỗi tiêu chí chấp nhận của story có ít nhất một kịch bản hoặc bước kiểm.
- [ ] Có luồng chính và ít nhất một luồng rẽ nhánh (lỗi, rỗng hoặc thiếu quyền).
- [ ] Mỗi kịch bản tự tạo dữ liệu giả và tự dọn, không phụ thuộc kịch bản khác.
- [ ] Dùng bộ chọn bền (vai trò, nhãn, `data-testid` đã có), không dùng vị trí hay lớp CSS dễ đổi.
- [ ] Chờ theo điều kiện (Playwright auto-wait), không dùng chờ cố định.
- [ ] Không dùng tài khoản/dữ liệu thật, không ghi mật khẩu hay token vào tệp.
- [ ] Đã chạy và ghi kết quả; chỉ ghi file trong `e2e/`.

## Ví dụ

**Đúng** (ví dụ minh hoạ, theo cấu hình của dự án):

~~~ts
test('thêm sản phẩm vào giỏ', async ({ page }) => {
  await page.goto('/items');
  await page.getByRole('button', { name: 'Thêm vào giỏ' }).first().click();
  await expect(page.getByText('Giỏ hàng (1)')).toBeVisible();
});
~~~

Có thêm kịch bản rẽ nhánh: hết hàng thì nút bị vô hiệu.

**Sai**: `await page.waitForTimeout(5000)` rồi bấm `div:nth-child(3) > .btn`, dùng tài khoản dùng chung. Lý do: chậm, dễ hỏng khi giao diện đổi và kịch bản làm bẩn dữ liệu của người khác.

## Lỗi thường gặp

- Kịch bản quá dài kiểm nhiều việc: tách theo từng tiêu chí để biết lỗi ở đâu.
- Phụ thuộc kết quả của kịch bản trước: mỗi kịch bản tự dựng bối cảnh.
- Bộ chọn mong manh: ưu tiên vai trò/nhãn; thiếu thì ghi QUESTIONS.md đề nghị frontend thêm.
- Chạy vào môi trường thật: chỉ chạy ở môi trường test.
- Kịch bản chập chờn: tìm nguyên nhân thay vì tăng thời gian chờ.
