# Cập nhật

Cập nhật giữ nguyên các phòng ban đã cài. Chỉ nhận tag dạng `vX.Y.Z` và **không bao giờ hạ phiên bản**.

## Bước 1. Xem đang cài bản nào, có bản mới không

```bash
~/.gc/scripts/update --check
```

Chỉ xem, không đổi gì. Trong ứng dụng gõ `/crew:status`.

Bản đã cài còn ghi ở trường `version` trong `.claude/crew.lock.json`. `~/.gc/VERSION` chỉ là bản tải về, không phải bản đã cài.

## Bước 2. (Tuỳ chọn) Xem trước

```bash
~/.gc/scripts/update --dry-run
```

## Bước 3. Cập nhật

```bash
~/.gc/scripts/update
```

Tự tìm tag mới nhất rồi cài lại các phòng ban đã cài trong dự án hiện tại. Trong ứng dụng gõ `/crew:update`. Bản cài cũ ở `~/.claude` (kiểu public) không còn được cập nhật: gỡ bằng `scripts/uninstall --scope public` rồi cài vào dự án.

| Muốn | Thêm vào lệnh |
| --- | --- |
| Đang không đứng trong dự án | `--target /đường/dẫn/dự-án` |
| Không cập nhật lệnh `/crew:*` cho ứng dụng | `--no-app` |

## Bước 4. Kiểm tra lại và duyệt

```bash
~/.gc/scripts/doctor --project .
```

Mở Pull Request cho leader duyệt thay đổi trong `.claude/`.

## Cập nhật thủ công từ một tag cụ thể

Dùng khi muốn ghim một bản cụ thể. Checkout đúng tag đó trong `~/.gc` rồi:

```bash
scripts/setup project --target /đường/dẫn/dự-án --upgrade 1.11.0
scripts/setup doctor --project /đường/dẫn/dự-án
```

`--upgrade` yêu cầu bạn đang đứng đúng tag đó, để không cài nhầm bản chưa duyệt. Nên làm qua Pull Request.

## Cập nhật cũng chạy được bằng lệnh cài

Chạy lại lệnh cài ở [Cài đặt](install.md#cách-1-một-lệnh-trên-terminal-khuyên-dùng) với tag mới cũng là một cách nâng cấp: đổi `v1.11.0` thành tag mới.

[← Về README](../README.md)
