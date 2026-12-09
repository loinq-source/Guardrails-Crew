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
rm -rf ~/.gc && git clone -q -b v1.10.0 --depth 1 https://github.com/loinq-source/Guardrails-Crew ~/.gc && ~/.gc/scripts/install --roles backend,frontend,qa
```

Đổi `backend,frontend,qa` thành các vai trò bạn cần (`backend frontend mobile qa devops security dba lead ba ux da doc pm cs`).

**Lệnh sẽ hỏi bạn lần lượt:**

1. **Kiểu cài**, chọn một trong hai:

   | Chọn | Cài vào đâu | Dùng khi |
   | --- | --- | --- |
   | **1. Local** | Vào dự án (thư mục đang đứng, hoặc `--target`) | Cả team dùng chung một dự án; cấu hình được commit và duyệt qua Pull Request |
   | **2. Public** | Vào `~/.claude` của user hiện tại trên máy này | Bạn muốn dùng ở mọi dự án của mình mà không cài từng dự án |

2. **Điều khoản rủi ro** của chế độ toàn quyền cho `cc-auto`. Gõ `dong y` để bật, hoặc Enter để bỏ qua. Xem [Điều khoản dịch vụ](terms.md) và [chế độ toàn quyền](departments.md#chế-độ-toàn-quyền-bypasspermissions).
3. **Cài ứng dụng** (`[Y/n]`): đăng ký các lệnh `/crew:*` để dùng trong VS Code hoặc Claude desktop. Enter là đồng ý.
4. **Thêm `~/.local/bin` vào `PATH`** nếu chưa có, để gõ được `cc-*` ngay.

Cuối cùng lệnh tự chạy `doctor` để kiểm tra. Xong thì sang [Bước 3](#bước-3-kiểm-tra).

Lệnh luôn cài đúng một **tag** (bản đã duyệt); bản clone không đúng tag thì nó từ chối chạy. Nó không tải gì khác ngoài GitHub (và gói công cụ ở Bước 1) và không tạo hay đọc secret. Chạy lại bao nhiêu lần cũng được vì đã có `rm -rf ~/.gc` ở đầu.

**Các tuỳ chọn có thể nối vào cuối lệnh:**

| Tuỳ chọn | Tác dụng |
| --- | --- |
| `--scope local` hoặc `--scope public` | chọn kiểu cài, không bị hỏi. Chạy không có bàn phím mà không có `--scope` thì mặc định là local |
| `--target /đường/dẫn` | (local) cài vào thư mục khác |
| `--leader @org/leaders` | (local) người hoặc nhóm duyệt mọi thay đổi cấu hình (ghi vào CODEOWNERS) |
| `--admin` | cài thêm gói quản trị cho máy chạy agent (cần quyền admin) |
| `--open-pr` | (local) tự tạo nhánh và mở Pull Request (cần `gh`) |
| `--accept-risk` / `--no-bypass` | đồng ý trước / bỏ qua điều khoản chế độ toàn quyền |
| `--no-app` | không đăng ký lệnh `/crew:*` cho ứng dụng |
| `--no-tools` | không tự cài công cụ còn thiếu |
| `--dry-run` | chỉ xem sẽ thay đổi gì, chưa ghi gì |

**Kiểu Public khác Local ở đâu:** chỉ cài cho user hiện tại của hệ điều hành, không đụng dự án nào và không đụng user khác. Nó chép bộ hook và vai trò vào `~/.claude/crew/`, thêm hook và quy tắc cấm vào `~/.claude/settings.json` (giữ nguyên cấu hình có sẵn) và tạo lệnh `cc-<vai trò>`. Hạn chế:

- Không có `cc-auto` (agent tự động cần gói quản trị và dự án).
- Không tạo `TASKS.md`, `QUESTIONS.md`, `CODEOWNERS`, workflow, pre-commit trong dự án; các tuỳ chọn `--target`, `--leader`, `--open-pr` không dùng được.
- Bản chép trong `~/.claude/crew/` được bảo vệ khỏi AI sửa hoặc xoá, nhưng bước kiểm tra toàn vẹn tự động chỉ kiểm bản trong dự án và gói quản trị. Cần mức bảo vệ cao thì cài thêm `--admin`.

**Muốn gõ ngắn hơn?** Thêm hàm `crew` vào `~/.zshrc` một lần:

```bash
crew() {
  local tag="${CREW_TAG:-v1.10.0}" dir="$HOME/.guardrails-crew-$tag"
  [ -d "$dir" ] || git clone -q --depth 1 -b "$tag" https://github.com/loinq-source/Guardrails-Crew "$dir" || return 1
  "$dir/scripts/install" --target "$PWD" "$@"
}
```

Sau đó chỉ cần `crew --roles backend,qa` trong thư mục dự án.

### Cách 2. Cài trong ứng dụng (không cần terminal)

Dành cho người chỉ dùng VS Code hoặc Claude desktop. Cách này cho các lệnh `/crew:...` trong khung chat; ít tính năng hơn cách 1 (xem [so sánh](app.md#khác-với-terminal-ở-đâu)).

1. Trong khung chat gõ: `/plugin marketplace add loinq-source/Guardrails-Crew`
2. Cài plugin `crew` (các lệnh), `common` (lớp bảo vệ chung) và plugin vai trò bạn cần (ví dụ `role-backend`) bằng giao diện `/plugin`.
3. Gõ `/crew:status` để kiểm tra, rồi `/crew:be` (hoặc `/crew:qa`...) để bật vai trò.

Chi tiết: [Dùng trong ứng dụng](app.md).

### Cách 3. Cài từng bước (cho leader)

Dùng khi bạn muốn tự kiểm soát từng bước, hoặc cài cho máy chạy agent. Luôn chạy từ bản clone đúng tag (làm theo Cách 1 cho đến khi có `~/.gc`, hoặc `git clone -b v1.10.0 --depth 1 <URL>`).

**3a. Gói quản trị** (một lần cho mỗi máy hoặc image chạy agent):

```bash
sudo scripts/setup admin --dry-run   # xem trước
sudo scripts/setup admin             # cài
```

Gói này đặt các quy tắc cấm và hook bắt buộc ở cấp máy, ở chế độ chỉ đọc nên agent không tự sửa được. Mặc định cài vào `/Library/Application Support/ClaudeCode` (macOS) hoặc `/etc/claude-code` (Linux). Trong container, gắn thư mục này chỉ đọc và chạy agent bằng user không phải root. Gỡ: `sudo scripts/install-managed --remove`.

**3b. Cài vào dự án:**

```bash
scripts/setup project --target /đường/dẫn/dự-án --roles backend,frontend,qa --leader @org/leaders
```

`--roles` nhận tên vai trò hoặc tên lệnh (`cc-be`, `be`). Lệnh này tạo:

- `.claude/crew/`: bản sao bộ hook và plugin đã khoá phiên bản.
- `.claude/settings.json`: hook chung và quy tắc cấm, giữ nguyên cấu hình có sẵn của dự án.
- `.claude/bin/cc-<vai trò>` và `cc-auto`: lệnh mở session.
- `CLAUDE.md`, `TASKS.md`, `QUESTIONS.md`, `.github/CODEOWNERS`, `.pre-commit-config.yaml`, `.semgrep.yml`, `.github/workflows/verify.yml`.

Chạy lại bao nhiêu lần cũng không hỏng; file bị sửa được sao lưu vào `.claude/crew-backup/<thời điểm>/`.

**3c. Kiểm tra:** xem Bước 3 bên dưới (`scripts/setup doctor --project ...`).

## Bước 3. Kiểm tra

```bash
~/.gc/scripts/doctor --project .      # bản local: đứng trong dự án
~/.gc/scripts/doctor --project ~      # bản public
```

`doctor` kiểm công cụ, phiên bản, cấu hình, rồi thử thật các thao tác bị cấm (đọc `.env`, xoá hook, commit `--no-verify`, push `main`...). Tất cả phải bị chặn. Kết quả là `PASS`, `WARN` hoặc `FAIL`; có `FAIL` thì thoát với mã 1 (xem [Sửa lỗi](troubleshooting.md)). Thêm `--require-managed` để coi thiếu gói quản trị là lỗi.

## Bước 4. Hoàn tất và dùng

- **Bản local:** commit và mở Pull Request cho leader duyệt. Trên GitHub nên bật: secret scanning, chặn push có secret, bảo vệ nhánh chính, CI bắt buộc, và bắt buộc leader duyệt với thư mục `.claude/`.
- **Mọi bản:** mở terminal mới rồi gõ `cc-be` (hoặc lệnh vai trò của bạn). Xem [Dùng hằng ngày](usage.md).

## Sau này

- Có bản mới: [Cập nhật](update.md).
- Không dùng nữa: [Gỡ cài đặt](uninstall.md).

[← Về README](../README.md)
