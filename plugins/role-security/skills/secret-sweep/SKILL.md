---
name: secret-sweep
description: Quét secret trong toàn bộ lịch sử git bằng Gitleaks. Dùng khi nghi lộ secret hoặc trước khi mở mã nguồn.
---

# secret-sweep

## Cần có trước khi bắt đầu

- Kho cần quét và phạm vi (toàn bộ lịch sử, hay nhánh cụ thể).
- Có `gitleaks` hay không; tệp cấu hình/allowlist của dự án nếu có.
- Quy trình xoay vòng secret của công ty: theo skill `security-policy` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Chạy `gitleaks git --redact` trên toàn bộ lịch sử.
2. Chỉ ghi loại, file, commit; không chép giá trị secret vào báo cáo.
3. Secret thật phải đổi (xoay vòng) ngay; ghi đề xuất cho leader.
4. Ghi báo cáo vào `reports/security/`.

## Mẫu đầu ra

```markdown
## Quét secret: <kho> - <ngày>

- Lệnh: `gitleaks git --redact` | Phạm vi: <toàn bộ lịch sử | ...>
- Tổng phát hiện: <n> (thật: <n>, nghi dương tính giả: <n>)

| Loại secret | File | Dòng | Commit (rút gọn) | Còn trong HEAD? | Đánh giá |
|---|---|---|---|---|---|
| <vd khoá cloud, token API> | <đường dẫn> | <n> | <sha7> | <có/không> | <thật/nghi giả + lý do> |

Giá trị secret: KHÔNG ghi trong báo cáo này (<REDACTED>).

### Đề xuất cho leader
1. Xoay vòng (thu hồi và cấp mới) secret: <loại, nơi cấp>
2. Dọn khỏi lịch sử (nếu leader quyết định): <ghi chú>
3. Chặn tái phát: <pre-commit/secret-scan>
```

## Kiểm trước khi xong

- [ ] Lệnh quét có `--redact`; báo cáo không chứa giá trị secret, kể cả một phần.
- [ ] Mỗi phát hiện nêu loại, file, dòng, commit; không nêu nội dung.
- [ ] Có phân loại thật hay nghi dương tính giả kèm lý do.
- [ ] Mỗi secret thật có đề xuất xoay vòng, người thực hiện là leader/chủ hệ thống.
- [ ] Đã nêu rõ secret còn trong HEAD hay chỉ nằm trong lịch sử.
- [ ] Báo cáo chỉ ghi trong `reports/security/`; không mở tệp `.env`/khoá để đối chiếu.

## Ví dụ

**Đúng**
~~~
| Khoá truy cập cloud | config/deploy.yaml | 14 | 1a2b3c4 | Không (đã xoá ở commit sau) | Thật; giá trị: <REDACTED>; cần xoay vòng |
~~~

**Sai**
~~~
Tìm thấy khoá AWS: <chuỗi khoá đầy đủ>, ở file config/deploy.yaml.
~~~
In giá trị secret vào báo cáo làm nó lộ thêm một chỗ nữa.

## Lỗi thường gặp

- Quên `--redact` rồi dán kết quả vào báo cáo: luôn bật cờ này.
- Cho rằng xoá khỏi HEAD là xong: secret trong lịch sử vẫn dùng được cho tới khi xoay vòng.
- Bỏ qua dương tính giả mà không ghi lý do: ghi để lần sau không phải rà lại.
- Tự mở tệp nhạy cảm để kiểm giá trị còn hiệu lực: không làm; để leader kiểm.
