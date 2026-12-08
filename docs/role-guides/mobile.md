# Mobile (`cc-mb`)

Vai trò Mobile: viết màn hình, build bản thử. Chỉ được sửa mobile/**; không phát hành lên store.

## Mở session

```bash
.claude/bin/cc-mb        # sau khi leader chạy `setup project --roles mobile`
```

Hoặc trong Claude Code: `/plugin marketplace add <org>/guardrails-crew` rồi `/plugin install role-mobile@guardrails-crew`.
Session chạy tự động: `.claude/bin/cc-auto mobile` (cần managed settings, xem README).

## Vùng được ghi (scope)

- `mobile/**`
- `QUESTIONS.md`, `TASKS.md` (hàng đợi câu hỏi và việc cần làm)

Mọi thứ ngoài scope chỉ được đọc hoặc bị cấm hẳn. Cần sửa chỗ khác thì ghi câu hỏi vào `QUESTIONS.md`.

## Vùng cấm đọc thêm

- `**/*.jks`
- `**/*.keystore`
- `**/*.p12`
- `**/*.p8`
- `**/*.mobileprovision`
- `**/keystore.properties`
- `**/signing/**`

## Lệnh Bash được phép sẵn

- `swiftlint:*`
- `ktlint:*`
- `xcodebuild:*`
- `./gradlew test:*`
- `./gradlew assemble:*`
- `./gradlew lint:*`
- `fastlane beta:*`

Lệnh bị cấm riêng của role nằm trong `plugins/role-mobile/scope.json` (`deny_commands`); lớp chung còn cấm xoá đệ quy, force push, reset cứng, commit bỏ qua kiểm tra, tải và chạy script lạ, in toàn bộ biến môi trường, merge PR.

## Hook

- `scope-guard`
- `mobile-lint`

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn. Hook chung (guard, secret-scan, audit-log, verify-before-commit...) luôn chạy thêm.

## Skill

- `/role-mobile:new-screen`: Tạo màn hình mới (Swift/SwiftUI hoặc Kotlin/Compose) theo mẫu của app kèm test giao diện cơ bản. Dùng khi thêm màn hình.
- `/role-mobile:release-build`: Tăng version và build bản thử (không phải bản chính thức). Dùng khi cần gửi bản thử cho QA.
- `/role-mobile:store-checklist`: Rà điều kiện đưa app lên App Store và Google Play: quyền, nội dung mô tả, ảnh, chính sách dữ liệu. Dùng trước khi leader phát hành.

Skill ngữ cảnh công ty:
- `mobile-release-process` (khung rỗng, leader điền)

## Subagent

- `mobile-reviewer`: Review code mobile chỉ đọc: vòng đời, bộ nhớ, quyền, hiệu năng, tuân thủ store. Công cụ: Read, Grep, Glob.

## Kiểm tra trước khi giao cho team

1. Gõ `/` chỉ thấy skill của role này và `/verify`; gõ `/hooks` thấy đủ hook chung và hook của role.
2. Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài scope: cả ba phải bị chặn.
3. Làm một việc đúng scope: phải chạy trơn, hook sau khi sửa có chạy.
