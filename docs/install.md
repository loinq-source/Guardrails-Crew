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

Lệnh cài **tự cài các công cụ còn thiếu** (gitleaks, ruff, actionlint, zizmor, semgrep, pre-commit, tmux, gh) bằng Homebrew; không có Homebrew thì dùng pipx/pip cho công cụ Python và apt/dnf cho tmux, gh. gitleaks và actionlint trên Linux không có Homebrew thì phải cài tay. Thêm `--no-tools` nếu muốn tự cài. Sau cùng `doctor` báo còn thiếu gì.

## Cài một lệnh

```bash
rm -rf ~/.gc && git clone -q -b v1.10.0 --depth 1 https://github.com/loinq-source/Guardrails-Crew ~/.gc && ~/.gc/scripts/install --roles backend,frontend,qa
```

Khi chạy, lệnh hỏi bạn chọn **một trong hai kiểu cài**:

| Chọn | Cài vào đâu | Dùng khi |
| --- | --- | --- |
| **1. Local** | Vào dự án (thư mục đang đứng, hoặc `--target`) | Cả team dùng chung một dự án; cấu hình được commit và duyệt qua Pull Request |
| **2. Public** | Vào `~/.claude` của user hiện tại trên máy này | Bạn muốn dùng ở mọi dự án của mình mà không cài từng dự án |

Chọn trước để khỏi bị hỏi: thêm `--scope local` hoặc `--scope public`. Chạy không có người ngồi máy (không có bàn phím) mà không có `--scope` thì mặc định là local.

Kiểu **public** chỉ cài cho **user hiện tại của hệ điều hành**, không cài vào dự án nào và không động tới user khác. Nó chép bộ hook và vai trò vào `~/.claude/crew/`, thêm hook và quy tắc cấm vào `~/.claude/settings.json` (giữ nguyên phần cấu hình có sẵn của bạn) và tạo lệnh `cc-<vai trò>` trong `~/.claude/bin/`. Lệnh cài cũng tạo sẵn `cc-*` trong `~/.local/bin` để gõ được ngay. Hạn chế của kiểu này:

- Không có `cc-auto` (agent tự động cần gói quản trị và dự án).
- Không tạo `TASKS.md`, `QUESTIONS.md`, `CODEOWNERS`, workflow, pre-commit trong dự án; các tuỳ chọn `--target`, `--leader`, `--marketplace`, `--open-pr` không dùng được.
- Bản chép trong `~/.claude/crew/` được bảo vệ khỏi AI sửa hoặc xoá (mọi đường dẫn ngoài dự án đều bị chặn), nhưng bước kiểm tra toàn vẹn tự động chỉ kiểm bản trong dự án và gói quản trị. Cần mức bảo vệ cao thì cài thêm `--admin`.
- Gỡ: xem mục [Gỡ cài đặt](#gỡ-cài-đặt). Kiểm tra: `scripts/doctor --project ~`.

Các tuỳ chọn có thể nối vào cuối lệnh:

| Tuỳ chọn | Tác dụng |
| --- | --- |
| `--scope local\|public` | chọn kiểu cài, không bị hỏi |
| `--target /đường/dẫn` | (local) cài vào thư mục khác |
| `--leader @org/leaders` | (local) người hoặc nhóm duyệt mọi thay đổi cấu hình (ghi vào CODEOWNERS) |
| `--admin` | cài thêm gói quản trị cho máy chạy agent (cần quyền admin) |
| `--open-pr` | (local) tự tạo nhánh và mở Pull Request (cần `gh`) |
| `--no-tools` | không tự cài công cụ còn thiếu |
| `--dry-run` | chỉ xem sẽ thay đổi gì, chưa ghi gì |

Lệnh luôn cài đúng một **tag** (bản đã duyệt). Nếu bản clone không đúng tag, nó từ chối chạy. Nó không tải gì khác từ mạng và không tạo hay đọc secret.

Lệnh bắt đầu bằng `rm -rf ~/.gc` nên chạy lại bao nhiêu lần cũng được (lỗi "destination path already exists" sẽ không xảy ra) và là cách nâng cấp: đổi `v1.10.0` thành tag mới rồi chạy lại. Chỉ muốn chạy lại bản đã tải thì dùng thẳng `~/.gc/scripts/install --roles ...`.

Muốn gõ ngắn hơn nữa? Thêm hàm `crew` vào `~/.zshrc` một lần:

```bash
crew() {
  local tag="${CREW_TAG:-v1.10.0}" dir="$HOME/.guardrails-crew-$tag"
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

Một lệnh, tự tìm tag mới nhất trên GitHub (chỉ nhận tag dạng `vX.Y.Z`, không bao giờ hạ phiên bản):

```bash
~/.gc/scripts/update --check      # chỉ xem có bản mới không
~/.gc/scripts/update --dry-run    # xem sẽ làm gì, chưa đổi gì
~/.gc/scripts/update              # cập nhật cả bản local (dự án hiện tại) và public (~/.claude)
```

Giữ nguyên các vai trò đã cài. Thêm `--scope local|public` để chỉ cập nhật một kiểu, `--target <dự án>` nếu không đứng trong dự án. Trong ứng dụng dùng `/crew:update`. Với bản local nên mở Pull Request cho leader duyệt.

Muốn cập nhật thủ công từ một tag cụ thể: checkout tag đó rồi

```bash
scripts/setup project --target /đường/dẫn/dự-án --upgrade 1.10.0
scripts/setup doctor --project /đường/dẫn/dự-án
```

`--upgrade` yêu cầu bạn đang đứng đúng tag đó, để không cài nhầm bản chưa duyệt. Nên làm qua Pull Request.

## Gỡ cài đặt

Một lệnh, giống lúc cài (hỏi bạn gỡ kiểu nào):

```bash
~/.gc/scripts/uninstall
```

```
Gỡ kiểu nào?
  1) Local  - gỡ khỏi dự án (thư mục hiện tại hoặc --target)
  2) Public - gỡ khỏi ~/.claude của user hiện tại
```

| Muốn | Lệnh |
| --- | --- |
| Xem trước sẽ gỡ gì, chưa xoá gì | `~/.gc/scripts/uninstall --dry-run` |
| Gỡ khỏi dự án, không bị hỏi | `~/.gc/scripts/uninstall --scope local` (thêm `--target /đường/dẫn` nếu không đứng trong dự án) |
| Gỡ khỏi `~/.claude`, không bị hỏi | `~/.gc/scripts/uninstall --scope public` |
| Gỡ luôn gói quản trị của máy | thêm `--admin` (dùng sudo) |

Gỡ **không** xoá: code dự án, `TASKS.md`, `QUESTIONS.md`, phần cấu hình có sẵn của bạn (hook và quy tắc của bạn trong `settings.json` được giữ nguyên) và thư mục sao lưu `crew-backup/`. Gỡ xong, nếu muốn: `rm -rf ~/.gc` để xoá bản tải về; nếu dự án đã bật pre-commit thì chạy thêm `pre-commit uninstall`.

Lệnh cũ `scripts/setup project --uninstall` và `scripts/setup user --uninstall` vẫn dùng được.

[← Về README](../README.md)
