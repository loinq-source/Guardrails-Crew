---
name: audit-deps
description: Quét lỗ hổng thư viện Python, Node và container image. Dùng định kỳ hoặc trước khi phát hành.
---

# audit-deps

## Cần có trước khi bắt đầu

- Các tệp khoá phụ thuộc: requirements*.txt, package-lock.json, v.v.; và image container cần quét.
- Công cụ khả dụng: `pip-audit`, `npm audit`, `trivy` (ghi rõ cái nào thiếu).
- Ngưỡng mức độ và thời hạn xử lý: theo skill `security-policy` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Chạy `pip-audit`, `npm audit`, `trivy` (nếu có) ở chế độ chỉ đọc.
2. Gom kết quả theo mức độ, thư viện, phiên bản sửa.
3. Đánh dấu cái nào thật sự bị khai thác được trong code của dự án.
4. Ghi báo cáo vào `reports/security/`; không tự nâng phiên bản.

## Mẫu đầu ra

```markdown
## Rà phụ thuộc: <dự án> - <ngày>

- Phạm vi quét: <Python | Node | image ...> | Công cụ: <tên + phiên bản>
- Không quét được: <hệ sinh thái/công cụ thiếu>

| Mức | Thư viện | Bản đang dùng | Bản sửa | Mã lỗ hổng (CVE/GHSA) | Khai thác được trong code? |
|---|---|---|---|---|---|
| <Cao/TB/Thấp> | <tên> | <ver> | <ver> | <ID> | <có/không/chưa rõ + căn cứ> |

### Tóm tắt
- Cao: <n> | Trung bình: <n> | Thấp: <n>

### Đề xuất (người sửa là dev/leader, không tự nâng bản)
1. <thư viện> -> <ver>: <ghi chú tương thích>
```

## Kiểm trước khi xong

- [ ] Ghi rõ phạm vi đã quét và phạm vi không quét được.
- [ ] Mỗi lỗ hổng có mã (CVE/GHSA), bản đang dùng và bản sửa.
- [ ] Kết quả gom theo mức độ rồi theo thư viện, không trùng dòng.
- [ ] Cột 'khai thác được' có căn cứ (đã tìm chỗ gọi trong code) hoặc ghi 'chưa rõ'.
- [ ] Không chạy lệnh nâng bản hay sửa tệp khoá; chỉ lệnh quét chế độ đọc.
- [ ] Báo cáo ghi trong `reports/security/`.

## Ví dụ

**Đúng**
~~~
| Cao | example-lib | 1.2.0 | 1.2.5 | CVE-0000-00000 | Có: src/upload.py gọi parse() với dữ liệu người dùng |
~~~

**Sai**
~~~
Đã chạy npm audit fix, mọi lỗ hổng đã được vá.
~~~
Tự nâng phiên bản vượt vai trò (chỉ báo cáo) và có thể phá vỡ tương thích.

## Lỗi thường gặp

- Chạy `npm audit fix`: là lệnh sửa; chỉ dùng `npm audit` để đọc.
- Coi mọi CVE đều nghiêm trọng như nhau: xét xem mã dự án có gọi đường dễ tổn thương không.
- Chỉ quét phụ thuộc trực tiếp: kết quả công cụ đã gồm phụ thuộc gián tiếp, đừng lọc bỏ.
- Im lặng khi thiếu công cụ: ghi rõ phạm vi chưa quét.
