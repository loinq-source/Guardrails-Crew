# Cài đặt

Dành cho leader. Mất khoảng vài phút.

## Cần chuẩn bị

Máy macOS, Linux hoặc WSL2 với các công cụ sau trong `PATH`:

| Công cụ | Để làm gì | Bắt buộc |
| --- | --- | --- |
| Python 3.9+ và git | chạy mọi script | Có |
| Claude Code | mở session theo vai trò | Có |
| gitleaks (khuyên dùng v8.21.2) | quét secret trước mỗi commit; thiếu thì **mọi commit bị chặn** | Có |
| ruff, actionlint, zizmor | kiểm tra code và workflow trước commit | Có |
| semgrep, pre-commit | kiểm tra thêm | Nên có |

Cài công cụ từ nguồn tin cậy của công ty, đừng để AI tự tải. Cài xong, chạy `doctor` (bước 3) sẽ báo còn thiếu gì.

## Cài một lệnh

Chạy trong thư mục dự án:

```bash
git clone -q -b v1.1.0 --depth 1 https://github.com/loinq-source/Guardrails-Crew ~/.gc && ~/.gc/scripts/install --roles backend,frontend,qa
```

Có thể nối thêm vào cuối:

| Tuỳ chọn | Tác dụng |
| --- | --- |
| `--target /đường/dẫn` | cài vào thư mục khác (mặc định là thư mục đang đứng) |
| `--leader @org/leaders` | người hoặc nhóm duyệt mọi thay đổi cấu hình (ghi vào CODEOWNERS) |
| `--admin` | cài thêm gói quản trị cho máy chạy agent (cần quyền admin) |
| `--open-pr` | tự tạo nhánh và mở Pull Request (cần `gh`) |
| `--dry-run` | chỉ xem sẽ thay đổi gì, chưa ghi gì |

Lệnh luôn cài đúng một **tag** (bản đã duyệt). Nếu bản clone không đúng tag, nó từ chối chạy. Nó không tải gì khác từ mạng và không tạo hay đọc secret.

Lần sau chạy lại thì dùng thẳng `~/.gc/scripts/install --roles ...`. Muốn nâng cấp: `rm -rf ~/.gc`, clone tag mới, chạy lại.

Muốn gõ ngắn hơn nữa? Thêm hàm `crew` vào `~/.zshrc` một lần:

```bash
crew() {
  local tag="${CREW_TAG:-v1.1.0}" dir="$HOME/.guardrails-crew-$tag"
  [ -d "$dir" ] || git clone -q --depth 1 -b "$tag" https://github.com/loinq-source/Guardrails-Crew "$dir" || return 1
  "$dir/scripts/install" --target "$PWD" "$@"
}
```

Sau đó chỉ cần `crew --roles backend,qa` trong thư mục dự án.

## Cài từng bước (tuỳ chọn)

Dùng khi bạn muốn tự kiểm soát từng bước. Luôn chạy từ bản clone đúng tag.

**Bước 1. Gói quản trị** (một lần cho mỗi máy hoặc image chạy agent):

```bash
sudo scripts/setup admin --dry-run   # xem trước
sudo scripts/setup admin             # cài
```

Gói này đặt các quy tắc cấm và hook bắt buộc ở cấp máy, ở chế độ chỉ đọc nên agent không tự sửa được. Mặc định cài vào `/Library/Application Support/ClaudeCode` (macOS) hoặc `/etc/claude-code` (Linux). Trong container, gắn thư mục này chỉ đọc và chạy agent bằng user không phải root. Gỡ: `sudo scripts/install-managed --remove`.

**Bước 2. Cài vào dự án:**

```bash
scripts/setup project --target /đường/dẫn/dự-án --roles backend,frontend,qa --leader @org/leaders
```

`--roles` nhận tên vai trò (`backend frontend mobile qa devops security dba lead ba ux da doc pm cs`) hoặc tên lệnh (`cc-be`, `be`). Lệnh này tạo:

- `.claude/crew/`: bản sao bộ hook và plugin đã khoá phiên bản.
- `.claude/settings.json`: hook chung và quy tắc cấm, giữ nguyên cấu hình có sẵn của dự án.
- `.claude/bin/cc-<vai trò>` và `cc-auto`: lệnh mở session.
- `CLAUDE.md`, `TASKS.md`, `QUESTIONS.md`, `.github/CODEOWNERS`, `.pre-commit-config.yaml`, `.semgrep.yml`, `.github/workflows/verify.yml`.

Chạy lại bao nhiêu lần cũng không hỏng; file bị sửa được sao lưu vào `.claude/crew-backup/<thời điểm>/`.

**Bước 3. Kiểm tra:**

```bash
scripts/setup doctor --project /đường/dẫn/dự-án
```

`doctor` kiểm công cụ, phiên bản, cấu hình, rồi thử thật các thao tác bị cấm (đọc `.env`, xoá hook, commit `--no-verify`, push `main`...). Tất cả phải bị chặn. Kết quả là `PASS`, `WARN` hoặc `FAIL`; có `FAIL` thì thoát với mã 1. Thêm `--require-managed` để coi thiếu gói quản trị là lỗi.

Sau khi cài, commit và mở Pull Request cho leader duyệt. Trên GitHub nên bật: secret scanning, chặn push có secret, bảo vệ nhánh chính, CI bắt buộc, và bắt buộc leader duyệt với thư mục `.claude/`.

## Nâng cấp

Checkout tag mới của repo này, rồi:

```bash
scripts/setup project --target /đường/dẫn/dự-án --upgrade 1.2.0
scripts/setup doctor --project /đường/dẫn/dự-án
```

`--upgrade` yêu cầu bạn đang đứng đúng tag đó, để không cài nhầm bản chưa duyệt. Nên làm qua Pull Request.

## Gỡ

```bash
scripts/setup project --target /đường/dẫn/dự-án --uninstall
```

Chỉ gỡ phần đã cài, giữ code dự án, `TASKS.md`, `QUESTIONS.md` và thư mục sao lưu. Nếu đã bật pre-commit, chạy thêm `pre-commit uninstall`.

[← Về README](../README.md)
