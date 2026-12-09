# Cài đặt

Mất khoảng vài phút. Làm lần lượt từ trên xuống; chọn **một** cách cài ở Bước 2.

Cập nhật và gỡ cài đặt ở trang riêng: [Cập nhật](update.md), [Gỡ cài đặt](uninstall.md).

## Bước 1. Chuẩn bị

Máy macOS, Linux hoặc WSL2 với các công cụ sau trong `PATH`:

| Công cụ | Để làm gì | Bắt buộc |
| --- | --- | --- |
| Python 3.9+ và git | chạy mọi script | Có |
| Claude Code | mở session theo vai trò | Có |
| gitleaks (khuyên dùng v8.21.2) | quét secret trước mỗi commit; thiếu thì **mọi commit bị chặn** | Có |
| ruff, actionlint, zizmor | kiểm tra code và workflow trước commit | Có |
| semgrep, pre-commit | kiểm tra thêm | Nên có |

Bạn **chỉ cần tự có** Python, git và Claude Code. Phần còn lại lệnh cài **tự cài** (gitleaks, ruff, actionlint, zizmor, semgrep, pre-commit, tmux, gh) bằng Homebrew; không có Homebrew thì dùng pipx/pip cho công cụ Python và apt/dnf cho tmux, gh. gitleaks và actionlint trên Linux không có Homebrew thì phải cài tay. Thêm `--no-tools` nếu muốn tự cài.

## Bước 2. Chọn một cách cài

| Cách | Hợp với ai | Độ khó |
| --- | --- | --- |
| [**Cách 1.** Một lệnh trên terminal](#cách-1-một-lệnh-trên-terminal-khuyên-dùng) | Hầu hết mọi người | Dễ nhất |
| [**Cách 2.** Trong ứng dụng, không cần terminal](#cách-2-cài-trong-ứng-dụng-không-cần-terminal) | Chỉ dùng VS Code hoặc Claude desktop | Dễ, nhưng ít tính năng |
| [**Cách 3.** Từng bước, tự kiểm soát](#cách-3-cài-từng-bước-cho-leader) | Leader cài cho cả team, cần bảo vệ cao | Nhiều bước nhất |

### Cách 1. Một lệnh trên terminal (khuyên dùng)

```bash
rm -rf ~/.gc && git clone -q -b v1.11.0 --depth 1 https://github.com/loinq-source/Guardrails-Crew ~/.gc && ~/.gc/scripts/install --dept dev
```

Đứng trong thư mục dự án rồi chạy. Đổi `dev` thành phòng bạn cần: `dev`, `product`, `data`, `support`. Mỗi lần cài **một phòng ban** và có sẵn **mọi vai trò** của phòng đó (không chọn từng vai trò); cài thêm phòng khác thì chạy lại với mã khác. Xem phòng nào có vai trò nào ở [Phòng ban](departments.md).

**Lệnh sẽ hỏi bạn lần lượt:**

1. **Điều khoản rủi ro** của chế độ toàn quyền cho `cc-auto`. Gõ `dong y` để bật, hoặc Enter để bỏ qua. Xem [Điều khoản dịch vụ](terms.md) và [chế độ toàn quyền](departments.md#chế-độ-toàn-quyền-bypasspermissions).
2. **Cài ứng dụng** (`[Y/n]`): đăng ký các lệnh `/crew:*` để dùng trong VS Code hoặc Claude desktop. Enter là đồng ý.
3. **Thêm `~/.local/bin` vào `PATH`** nếu chưa có, để gõ được `cc-auto` ngay.

Cuối cùng lệnh tự chạy `doctor` để kiểm tra. Xong thì sang [Bước 3](#bước-3-kiểm-tra).

Lệnh luôn cài đúng một **tag** (bản đã duyệt); bản clone không đúng tag thì nó từ chối chạy. Nó không tải gì khác ngoài GitHub (và gói công cụ ở Bước 1) và không tạo hay đọc secret. Chạy lại bao nhiêu lần cũng được vì đã có `rm -rf ~/.gc` ở đầu.

**Các tuỳ chọn có thể nối vào cuối lệnh:**

| Tuỳ chọn | Tác dụng |
| --- | --- |
| `--target /đường/dẫn` | cài vào thư mục dự án khác (mặc định: thư mục đang đứng) |
| `--leader @org/leaders` | người hoặc nhóm duyệt mọi thay đổi cấu hình (ghi vào CODEOWNERS) |
| `--admin` | cài thêm gói quản trị cho máy chạy agent (cần quyền admin) |
| `--open-pr` | tự tạo nhánh và mở Pull Request (cần `gh`) |
| `--accept-risk` / `--no-bypass` | đồng ý trước / bỏ qua điều khoản chế độ toàn quyền |
| `--no-app` | không đăng ký lệnh `/crew:*` cho ứng dụng |
| `--no-tools` | không tự cài công cụ còn thiếu |
| `--dry-run` | chỉ xem sẽ thay đổi gì, chưa ghi gì |

> Bản cài vào `~/.claude` (kiểu "Public") đã bỏ vì `cc-auto` cần worktree của dự án. Đã cài kiểu đó từ trước thì gỡ bằng `~/.gc/scripts/uninstall --scope public`, rồi cài lại vào dự án như trên.

**Muốn gõ ngắn hơn?** Thêm hàm `crew` vào `~/.zshrc` một lần:

```bash
crew() {
  local tag="${CREW_TAG:-v1.11.0}" dir="$HOME/.guardrails-crew-$tag"
  [ -d "$dir" ] || git clone -q --depth 1 -b "$tag" https://github.com/loinq-source/Guardrails-Crew "$dir" || return 1
  "$dir/scripts/install" --target "$PWD" "$@"
}
```

Sau đó chỉ cần `crew --dept dev` trong thư mục dự án.

### Cách 2. Cài trong ứng dụng (không cần terminal)

Dành cho người chỉ dùng VS Code hoặc Claude desktop. Cách này cho các lệnh `/crew:...` trong khung chat; ít tính năng hơn cách 1 (xem [so sánh](app.md#khác-với-terminal-ở-đâu)).

1. Trong khung chat gõ: `/plugin marketplace add loinq-source/Guardrails-Crew`
2. Cài plugin `crew` (các lệnh) bằng giao diện `/plugin`.
3. Gõ `/crew:install dev` để cài một phòng ban (có sẵn mọi vai trò của phòng), rồi `/crew:status` để kiểm tra.

Chi tiết: [Dùng trong ứng dụng](app.md).

### Cách 3. Cài từng bước (cho leader)

Dùng khi bạn muốn tự kiểm soát từng bước, hoặc cài cho máy chạy agent. Luôn chạy từ bản clone đúng tag (làm theo Cách 1 cho đến khi có `~/.gc`, hoặc `git clone -b v1.11.0 --depth 1 <URL>`).

**3a. Gói quản trị** (một lần cho mỗi máy hoặc image chạy agent):

```bash
sudo scripts/setup admin --dry-run   # xem trước
sudo scripts/setup admin             # cài
```

Gói này đặt các quy tắc cấm và hook bắt buộc ở cấp máy, ở chế độ chỉ đọc nên agent không tự sửa được. Mặc định cài vào `/Library/Application Support/ClaudeCode` (macOS) hoặc `/etc/claude-code` (Linux). Trong container, gắn thư mục này chỉ đọc và chạy agent bằng user không phải root. Gỡ: `sudo scripts/install-managed --remove`.

**3b. Cài vào dự án:**

```bash
scripts/setup project --target /đường/dẫn/dự-án --dept dev --leader @org/leaders
```

`--dept` nhận mã phòng ban (`dev`, `product`, `data`, `support`) và cài mọi vai trò của phòng. Lệnh này tạo:

- `.claude/crew/`: bản sao bộ hook và plugin đã khoá phiên bản.
- `.claude/settings.json`: hook chung và quy tắc cấm, giữ nguyên cấu hình có sẵn của dự án.
- `.claude/bin/cc-auto` và `crew-dispatch`: mở phòng ban (`cc-auto <mã-phòng>`) và giao việc giữa các phòng.
- `CLAUDE.md`, `TASKS.md`, `QUESTIONS.md`, `.github/CODEOWNERS`, `.pre-commit-config.yaml`, `.semgrep.yml`, `.github/workflows/verify.yml`.

Chạy lại bao nhiêu lần cũng không hỏng; file bị sửa được sao lưu vào `.claude/crew-backup/<thời điểm>/`.

**3c. Kiểm tra:** xem Bước 3 bên dưới (`scripts/setup doctor --project ...`).

## Bước 3. Kiểm tra

```bash
~/.gc/scripts/doctor --project .      # đứng trong dự án
```

`doctor` kiểm công cụ, phiên bản, cấu hình, rồi thử thật các thao tác bị cấm (đọc `.env`, xoá hook, commit `--no-verify`, push `main`...). Tất cả phải bị chặn. Kết quả là `PASS`, `WARN` hoặc `FAIL`; có `FAIL` thì thoát với mã 1 (xem [Sửa lỗi](troubleshooting.md)). Thêm `--require-managed` để coi thiếu gói quản trị là lỗi.

## Bước 4. Hoàn tất và dùng

- Commit và mở Pull Request cho leader duyệt. Trên GitHub nên bật: secret scanning, chặn push có secret, bảo vệ nhánh chính, CI bắt buộc, và bắt buộc leader duyệt với thư mục `.claude/`.
- Mở terminal mới rồi gõ `cc-auto dev` (hoặc phòng bạn đã cài). Xem [Dùng hằng ngày](usage.md).

## Sau này

- Có bản mới: [Cập nhật](update.md).
- Không dùng nữa: [Gỡ cài đặt](uninstall.md).

[← Về README](../README.md)
