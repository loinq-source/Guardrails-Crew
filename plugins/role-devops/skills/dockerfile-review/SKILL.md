---
name: dockerfile-review
description: Rà Dockerfile: base image khoá digest, user không phải root, layer cache, không để secret trong image. Dùng khi sửa hoặc thêm Dockerfile.
---

# dockerfile-review

## Cần có trước khi bắt đầu

- Đường dẫn Dockerfile cần rà (và `.dockerignore` cạnh nó).
- Mục đích image (chạy dịch vụ, job, công cụ build) và nền tảng đích.
- Chuẩn base image/registry của công ty: theo skill `deploy-process` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Chạy `hadolint` nếu có.
2. Kiểm tra base image có tag cố định hoặc digest, `USER` không phải root, không `COPY` file nhạy cảm.
3. Build thử, quét bằng `trivy image` nếu có.
4. Báo cáo theo mức độ và sửa trong `Dockerfile*`.

## Mẫu đầu ra

```markdown
## Rà Dockerfile: <đường dẫn>

- Hadolint: <số lỗi/cảnh báo | không có hadolint>
- Build thử: <thành công | lỗi ...>
- Trivy image: <số lỗ hổng CRITICAL/HIGH | không có trivy>

| Mức | Vị trí (dòng) | Vấn đề | Cách sửa |
|---|---|---|---|
| <Cao/Trung bình/Thấp> | <Dockerfile:N> | <mô tả> | <đề xuất> |

### Kiểm nhanh
- Base image cố định tag/digest: <có | không>
- `USER` không phải root: <có | không>
- Không COPY file nhạy cảm (.env, khoá): <đạt | vi phạm>
- Thứ tự layer tận dụng cache: <đạt | cần đổi>
- Secret không nằm trong ARG/ENV/layer: <đạt | vi phạm>

### Đã sửa
- <thay đổi trong Dockerfile*>
```

## Kiểm trước khi xong

- [ ] Dòng `FROM` không dùng `latest` hoặc không tag; có tag cố định hoặc digest.
- [ ] Có `USER` chạy ứng dụng bằng tài khoản không phải root.
- [ ] Không có `COPY . .` kéo theo `.env`, khoá, `.git`; `.dockerignore` loại chúng.
- [ ] Không có secret trong `ARG`, `ENV` hay `RUN` (kể cả giá trị mẫu trông như thật).
- [ ] Lệnh cài phụ thuộc đặt trước `COPY` mã nguồn để tận dụng cache; gộp `RUN` dọn cache cùng lớp.
- [ ] Đã chạy hadolint và build thử (hoặc ghi rõ công cụ nào thiếu).
- [ ] Chỉ sửa trong `**/Dockerfile*`; phần ngoài scope ghi vào QUESTIONS.md.

## Ví dụ

**Đúng**
~~~dockerfile
FROM example.com/base/python:3.12-slim@sha256:0000000000000000000000000000000000000000000000000000000000000000
RUN useradd --system app
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/
USER app
~~~

**Sai**
~~~dockerfile
FROM python:latest
ENV API_TOKEN=<REDACTED>
COPY . .
~~~
Base `latest` không tái lập được, token nằm lại trong layer, `COPY . .` có thể kéo `.env`, chạy bằng root.

## Lỗi thường gặp

- Xoá secret ở layer sau tưởng là sạch: layer trước vẫn chứa; dùng build secret mount hoặc không đưa vào image.
- Chỉ nhìn hadolint: vẫn phải đọc tay phần COPY và ENV.
- Ghim digest nhưng không ghi version bên cạnh: thêm tag trước digest để người đọc biết bản nào.
- Đổi USER làm hỏng quyền ghi thư mục: build thử và kiểm tra thư mục cần ghi có chown đúng.
