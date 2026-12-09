# Cập nhật

Cập nhật giữ nguyên các vai trò đã cài. Chỉ nhận tag dạng `vX.Y.Z` và **không bao giờ hạ phiên bản**.

## Bước 1. Xem đang cài bản nào, có bản mới không

```bash
~/.gc/scripts/update --check
```

Chỉ xem, không đổi gì. Trong ứng dụng gõ `/crew:status`.

Bản đã cài còn ghi ở trường `version` trong `.claude/crew.lock.json` (local) hoặc `~/.claude/crew.lock.json` (public). `~/.gc/VERSION` chỉ là bản tải về, không phải bản đã cài.

## Bước 2. (Tuỳ chọn) Xem trước

```bash
~/.gc/scripts/update --dry-run
```

## Bước 3. Cập nhật

```bash
~/.gc/scripts/update
```

Tự tìm tag mới nhất, cập nhật cả bản local (dự án hiện tại) và public (`~/.claude`). Trong ứng dụng gõ `/crew:update`.

| Muốn | Thêm vào lệnh |
| --- | --- |
| Chỉ cập nhật một kiểu | `--scope local` hoặc `--scope public` |
| Đang không đứng trong dự án | `--target /đường/dẫn/dự-án` |
| Không cập nhật lệnh `/crew:*` cho ứng dụng | `--no-app` |

## Bước 4. Kiểm tra lại và duyệt

```bash
~/.gc/scripts/doctor --project .
```

Với bản local, mở Pull Request cho leader duyệt thay đổi trong `.claude/`.

## Cập nhật thủ công từ một tag cụ thể

Dùng khi muốn ghim một bản cụ thể. Checkout đúng tag đó trong `~/.gc` rồi:

```bash
scripts/setup project --target /đường/dẫn/dự-án --upgrade 1.10.0
scripts/setup doctor --project /đường/dẫn/dự-án
```

`--upgrade` yêu cầu bạn đang đứng đúng tag đó, để không cài nhầm bản chưa duyệt. Nên làm qua Pull Request.

## Cập nhật cũng chạy được bằng lệnh cài

Chạy lại lệnh cài ở [Cài đặt](install.md#cách-1-một-lệnh-trên-terminal-khuyên-dùng) với tag mới cũng là một cách nâng cấp: đổi `v1.10.0` thành tag mới.

[← Về README](../README.md)
