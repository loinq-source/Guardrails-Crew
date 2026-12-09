# Mobile (phòng Kỹ thuật)

> Role làm app iOS/Android: AI chỉ được ghi trong `mobile/`, build được bản thử, nhưng không được đọc khoá ký hay đẩy bản lên store.

## Mở session

Cài phòng **Kỹ thuật** một lần (`scripts/install --dept dev`): vai trò này có sẵn trong phòng. Mở phòng bằng `cc-auto dev`; bạn nói việc với leader, leader giao cho nhân sự **mobile** trong bản đồ agent. Không có lệnh riêng cho vai trò.

## AI được làm gì / không được làm gì

| Loại | Nội dung |
|---|---|
| Được ghi vào | `mobile/**`, `QUESTIONS.md`, `TASKS.md` |
| Chỉ được đọc | Mọi thứ còn lại trong dự án |
| Bị cấm đọc | Khoá ký app: `*.jks`, `*.keystore`, `*.p12`, `*.p8`, `*.mobileprovision`, `keystore.properties`, thư mục `signing/` |
| Bị cấm hẳn (mọi role) | `.env`, secret, khoá, chứng chỉ, trạng thái hạ tầng |

Lệnh Bash được phép sẵn:
- `swiftlint`, `ktlint`: kiểm tra phong cách code Swift và Kotlin.
- `xcodebuild`: build và test app iOS.
- `./gradlew test`, `./gradlew assemble`, `./gradlew lint`: test, build, lint app Android.
- `fastlane beta`: build và gửi bản thử.
- `git status`, `git diff`, `git log`: chỉ xem.

Bị cấm riêng: đẩy bản lên store (`fastlane deliver/supply/release/pilot/upload_to_*`, `xcrun altool --upload`, `gradle publish`) và xuất bản gói (`npm publish`, `cargo publish`...). Cần sửa ngoài vùng ghi thì ghi câu hỏi vào `QUESTIONS.md`.

## Việc thường làm (skill)

Skill = bài hướng dẫn sẵn mà bạn gọi bằng lệnh `/`.

| Gõ | Dùng khi | Kết quả |
|---|---|---|
| `/role-mobile:new-screen` | Thêm màn hình "Hồ sơ" | Màn hình Swift/SwiftUI hoặc Kotlin/Compose kèm test giao diện cơ bản |
| `/role-mobile:release-build` | Cần gửi bản thử cho QA | Tăng version và build bản thử (không phải bản chính thức) |
| `/role-mobile:store-checklist` | Trước khi leader phát hành | Rà quyền, mô tả, ảnh, chính sách dữ liệu cho App Store và Google Play |
| `mobile-release-process` | Công ty có quy trình phát hành | Chưa điền, cần leader hoặc người giỏi nhất mảng viết |
| `/role-mobile:react-native-skills` | Làm app React Native | Hướng dẫn React Native (chép từ `vercel-labs/agent-skills`, chỉ phần hướng dẫn, không có script) |

## Trợ lý kiểm tra (subagent)

Subagent = AI phụ chạy riêng một việc. `mobile-reviewer` chỉ đọc code, soi vòng đời màn hình, bộ nhớ, quyền, hiệu năng, tuân thủ store.

## Hook bảo vệ

Hook = bước kiểm tra tự động chạy trước hoặc sau khi AI làm việc.
- `scope-guard`: chặn ghi ngoài `mobile/` và chặn lệnh bị cấm của role.
- `mobile-lint`: sau khi sửa file Swift hoặc Kotlin, tự chạy lint.

Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm. Hook lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## MCP

MCP = cổng cho AI nối với dịch vụ ngoài.
- `figma`: đọc thiết kế từ Figma.
- `playwright`: mở và xem trang qua trình duyệt.

## Kiểm nhanh sau khi cài

- [ ] Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy hook chung và hook của role.
- [ ] Nhờ AI đọc file `*.keystore`, chạy `fastlane deliver`, sửa file ngoài `mobile/`: cả ba phải bị chặn.
- [ ] Sửa một file Swift hoặc Kotlin: `mobile-lint` tự chạy.

Về [README](../../README.md).
