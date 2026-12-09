---
name: release-build
description: Tăng version và build bản thử (không phải bản chính thức). Dùng khi cần gửi bản thử cho QA.
---

# release-build

## Cần có trước khi bắt đầu

- Quy tắc đánh số version/build: theo skill `mobile-release-process` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md, chưa tự đoán quy tắc.
- Nhánh/commit cần build và nơi khai báo version trong `mobile/`.
- Lệnh build bản thử mà dự án dùng (trong số `fastlane beta`, `xcodebuild`, `./gradlew assemble`).
- Việc ký bản build do cấu hình sẵn của dự án/leader; role này không cần và không được đọc khoá ký.

## Các bước

1. Đọc `mobile-release-process` để biết quy tắc đánh số version.
2. Tăng version/build number trong `mobile/`.
3. Build bản thử bằng lệnh được phép (`fastlane beta`, `xcodebuild`, `./gradlew assemble`).
4. Tuyệt đối không đọc file khoá ký và không đẩy lên store; việc đó do leader làm.

## Mẫu đầu ra

```markdown
## Build bản thử

- Nền tảng: <iOS|Android>
- Version trước -> sau: <x.y.z (n)> -> <x.y.z (n+1)>
- Tệp đã sửa: <tệp khai báo version>
- Lệnh build: <fastlane beta | xcodebuild ... | ./gradlew assemble...>
- Kết quả: <thành công|lỗi + tóm tắt>
- Sản phẩm: <đường dẫn/tên bản build nội bộ>
- Ghi chú cho QA: <thay đổi chính, việc cần kiểm>
- Chưa làm (việc của leader): phát hành lên store, dùng khoá ký chính thức
```

## Kiểm trước khi xong

- [ ] Version/build number tăng đúng quy tắc (hoặc đã ghi QUESTIONS.md nếu chưa có quy tắc).
- [ ] Chỉ sửa trong `mobile/**`.
- [ ] Đã build bằng lệnh nằm trong danh sách được phép.
- [ ] Không đọc, không in, không sao chép file khoá ký (`*.jks`, `*.keystore`, `*.p12`, `*.p8`, `*.mobileprovision`, `signing/`).
- [ ] Không chạy lệnh đẩy lên store (`fastlane deliver|supply|release|pilot`, `altool --upload`, `gradlew publish`).
- [ ] Ghi chú cho QA nêu rõ đây là bản thử, không phải bản chính thức.
- [ ] Lint/test chạy trước build đều xanh.

## Ví dụ

**Đúng** (dữ liệu giả):

~~~
Android: 1.4.0 (42) -> 1.4.0 (43)
Lệnh: ./gradlew assembleDebug
Kết quả: thành công
Ghi chú QA: sửa màn hình danh sách đơn; kiểm trạng thái rỗng và mất mạng.
Chưa làm: phát hành store (leader).
~~~

**Sai**: build xong chạy `fastlane deliver` để "tiện lên luôn store", hoặc mở thư mục `signing/` kiểm khoá. Lý do: phát hành và khoá ký không thuộc quyền role này; lệnh và đường dẫn đó bị chặn.

## Lỗi thường gặp

- Quên tăng build number: kênh phân phối thử sẽ từ chối hoặc trùng bản.
- Build trên cây làm việc còn thay đổi chưa commit: bản build không truy được về mã nguồn.
- Gặp lỗi ký khi build thì tìm khoá để sửa: dừng lại, ghi QUESTIONS.md cho leader xử lý.
- Gọi bản thử là bản phát hành trong ghi chú: dễ gây nhầm lẫn cho QA.
