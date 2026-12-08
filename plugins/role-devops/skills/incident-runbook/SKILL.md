---
name: incident-runbook
description: Thu thập log, dựng timeline và liệt kê bước xử lý cho một sự cố. Dùng khi có sự cố cần điều tra; chỉ đọc, không thao tác trên prod.
---

# incident-runbook

## Cần có trước khi bắt đầu

- Mô tả sự cố: triệu chứng, thời điểm bắt đầu (kèm múi giờ), hệ thống/dịch vụ bị ảnh hưởng.
- Nguồn log và sự kiện được đọc: file log, `kubectl get/describe`, `git log` các thay đổi gần đây.
- Quy trình ứng cứu/escalation của công ty: theo skill `deploy-process` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Thu thập log, sự kiện, thay đổi gần đây (chỉ lệnh đọc: `kubectl get/describe`, `git log`).
2. Dựng timeline theo thời gian: dấu hiệu đầu, thay đổi gần nhất, tác động.
3. Đề xuất bước khắc phục và rollback; ghi vào báo cáo.
4. Mọi thao tác thay đổi trên prod do leader làm; ghi đề xuất vào QUESTIONS.md.

## Mẫu đầu ra

```markdown
## Sự cố: <tên ngắn>

- Mức độ: <ước lượng + căn cứ>
- Phát hiện lúc: <thời điểm> | Ảnh hưởng: <ai/chức năng nào, từ khi nào>

### Timeline
| Giờ | Sự kiện | Nguồn |
|---|---|---|
| <hh:mm> | <dấu hiệu đầu tiên> | <log/lệnh> |
| <hh:mm> | <thay đổi gần nhất: deploy/config> | <git log/...> |

### Giả thuyết nguyên nhân
1. <giả thuyết> - bằng chứng: <...> - độ chắc: <cao/vừa/thấp>

### Đề xuất khắc phục (leader thực hiện)
1. <bước> - lệnh/thao tác: <...> - tác động: <...>

### Rollback
- <cách quay lại bản trước, điều kiện kích hoạt>

### Việc còn chưa rõ
- <câu hỏi, đã ghi QUESTIONS.md>
```

## Kiểm trước khi xong

- [ ] Mọi lệnh đã chạy đều chỉ đọc (get, describe, logs, git log); không có apply/delete/restart.
- [ ] Timeline sắp theo thời gian, mỗi dòng có nguồn kiểm chứng được.
- [ ] Có mục thay đổi gần nhất trước giờ xảy ra sự cố (deploy, config, phụ thuộc).
- [ ] Giả thuyết tách khỏi sự thật đã quan sát; mỗi giả thuyết có bằng chứng và độ chắc.
- [ ] Có bước khắc phục và rollback, ghi rõ do leader thực hiện.
- [ ] Log trích vào báo cáo đã che token, mật khẩu, dữ liệu cá nhân (<REDACTED>).

## Ví dụ

**Đúng**
~~~
| 09:12 | Tỉ lệ 5xx của api.example.com tăng từ 0% lên 18% | kubectl logs (đọc) |
| 09:05 | Deploy bản 1.8.0 hoàn tất | git log main |
Giả thuyết 1: bản 1.8.0 đổi cấu hình pool DB - độ chắc: vừa.
Đề xuất (leader làm): rollback về 1.7.3.
~~~

**Sai**
~~~
Đã chạy kubectl rollout restart để thử lại, hết lỗi.
~~~
Thao tác thay đổi trên prod thuộc về leader; hơn nữa mất bằng chứng và không rõ nguyên nhân.

## Lỗi thường gặp

- Kết luận nguyên nhân quá sớm: ghi là giả thuyết cho tới khi có bằng chứng trực tiếp.
- Quên múi giờ khi ghép log của nhiều nguồn: quy về một múi giờ và ghi rõ.
- Dán log nguyên văn có token hoặc email người dùng: che trước khi đưa vào báo cáo.
- Tự khắc phục trên prod: chỉ đề xuất, ghi vào QUESTIONS.md cho leader.
