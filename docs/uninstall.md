# Gỡ cài đặt

## Bước 1. Xem trước sẽ gỡ gì (không xoá gì)

```bash
~/.gc/scripts/uninstall --dry-run
```

## Bước 2. Gỡ

```bash
~/.gc/scripts/uninstall
```

Lệnh hỏi bạn gỡ kiểu nào:

```text
Gỡ kiểu nào?
  1) Local  - gỡ khỏi dự án (thư mục hiện tại hoặc --target)
  2) Public - gỡ khỏi ~/.claude của user hiện tại
```

Muốn khỏi bị hỏi:

| Muốn | Lệnh |
| --- | --- |
| Gỡ khỏi dự án | `~/.gc/scripts/uninstall --scope local` (thêm `--target /đường/dẫn` nếu không đứng trong dự án) |
| Gỡ khỏi `~/.claude` | `~/.gc/scripts/uninstall --scope public` |
| Gỡ luôn gói quản trị của máy | thêm `--admin` (dùng sudo) |

Trong ứng dụng gõ `/crew:uninstall public` (hoặc `local`; thêm `dry-run` để xem trước). Cần có `~/.gc`.

## Bước 3. Dọn nốt (tuỳ chọn)

```bash
rm -rf ~/.gc                 # xoá bản tải về
rm -f ~/.claude/crew-risk-accepted   # thu hồi xác nhận chế độ toàn quyền (nếu còn)
pre-commit uninstall         # nếu dự án đã bật pre-commit
```

## Gỡ không xoá gì của bạn

Gỡ **không** xoá: code dự án, `TASKS.md`, `QUESTIONS.md`, phần cấu hình có sẵn của bạn (hook và quy tắc của bạn trong `settings.json` được giữ nguyên) và thư mục sao lưu `crew-backup/`.

Lệnh cũ `scripts/setup project --uninstall` và `scripts/setup user --uninstall` vẫn dùng được.

[← Về README](../README.md)
