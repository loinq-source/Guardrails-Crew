# Cài đặt và nâng cấp

Dành cho leader. Yêu cầu máy, cài vào dự án, kiểm tra, nâng cấp và gỡ.

## Cài nhanh (một lệnh)

```bash
git clone --depth 1 --branch v1.1.0 https://github.com/loinq-source/Guardrails-Crew.git ~/.guardrails-crew && ~/.guardrails-crew/scripts/install --roles backend,frontend,qa --target /đường/dẫn/dự-án
```

`scripts/install` chạy lần lượt: (tuỳ chọn `--admin`) gói quản trị, `setup project`, rồi `doctor`; dừng ở bước nào lỗi. Từ chối chạy nếu bản clone không đúng một tag. Các cờ: `--roles` (bắt buộc), `--target`, `--leader`, `--marketplace`, `--admin`, `--open-pr`, `--dry-run`. Không tải gì khác từ internet, không sửa cấu hình shell của bạn. Muốn tự làm từng bước thì xem các mục sau.

### Rút gọn thành một lệnh `crew`

Thêm vào `~/.zshrc` (hoặc `~/.bashrc`) một lần:

```bash
crew() {
  local tag="${CREW_TAG:-v1.1.0}" dir="$HOME/.guardrails-crew-$tag"
  [ -d "$dir" ] || git clone --depth 1 --branch "$tag" https://github.com/loinq-source/Guardrails-Crew.git "$dir" || return 1
  "$dir/scripts/install" --target "$PWD" "$@"
}
```

Rồi trong thư mục dự án: `crew --roles backend,frontend,qa` (thêm `--admin`, `--leader @org/leaders`, `--dry-run` tuỳ ý). Nâng cấp: `CREW_TAG=v1.2.0 crew --roles ...`.

## Yêu cầu

Chạy được trên macOS, Linux và WSL2.

| Công cụ | Dùng để | Bắt buộc |
| --- | --- | --- |
| Python 3.9+ và git | mọi hook và script (chỉ dùng thư viện chuẩn) | Có |
| Claude Code | chạy session theo role | Có |
| gitleaks (khuyên dùng v8.21.2) | quét secret ở cổng commit; thiếu thì mọi commit bị chặn | Có |
| ruff, actionlint, zizmor | lint backend và workflow ở cổng commit và `/verify` | Có |
| semgrep | bước Semgrep của `/verify` (cần file `.semgrep.yml`, `setup` tạo sẵn) | Nên có |
| pre-commit | lớp kiểm tra ở cấp git, độc lập với hook của Claude | Nên có |

`setup doctor` báo công cụ nào còn thiếu. Công cụ cài từ nguồn tin cậy của công ty, đừng để agent tự tải. Trên máy chạy agent, đảm bảo các công cụ nằm trong `PATH` của user chạy agent.

## Cài đặt (leader)

Luôn cài từ **bản clone đúng tag** của repo này (ví dụ `git clone --branch v1.1.0 ...`). Script không tải gì từ internet, không đọc hay tạo secret, không đụng file `.env`.

## Bước 1: cài gói quản trị (một lần cho mỗi máy hoặc image chạy agent)

```bash
sudo scripts/setup admin --dry-run   # xem trước
sudo scripts/setup admin             # cài
```

Mặc định cài vào `/Library/Application Support/ClaudeCode` (macOS) hoặc `/etc/claude-code` (Linux). Kết quả: `managed-settings.json` (quy tắc cấm về secret và môi trường prod, sandbox bắt buộc, tắt chế độ bỏ qua quyền), các hook bắt buộc (guard, sensitive-read-block, config-watch, integrity-check, audit-log), dấu vân tay bộ hook (`MANIFEST.sha256`, `FINGERPRINT`), tất cả đặt chỉ đọc. Trong container, gắn thư mục này ở chế độ chỉ đọc và chạy agent bằng user không phải root. Dùng `--dir DIR` nếu muốn cài vào thư mục khác, `--remove` để gỡ.

## Bước 2: cài vào dự án (một lần cho mỗi repo)

```bash
scripts/setup project --target /đường/dẫn/dự-án --roles backend,frontend,qa --leader @org/leaders --dry-run
scripts/setup project --target /đường/dẫn/dự-án --roles backend,frontend,qa --leader @org/leaders
```

- `--roles`: tên role (`backend`, `devops`...) hoặc alias (`cc-be`, `be`). Role có sẵn: `backend frontend mobile qa devops security dba lead ba ux da doc pm cs`.
- `--leader`: người hoặc nhóm sở hữu `.claude/`, workflow và `CODEOWNERS` (ví dụ `@org/leaders`).
- `--marketplace org/guardrails-crew`: ghi danh mục plugin vào cấu hình project để thành viên được gợi ý cài.
- `--open-pr`: tạo nhánh `chore/guardrails-crew-<phiên-bản>`, commit và mở Pull Request (cần `gh`). Không có cờ này thì chỉ ghi file, bạn tự commit.
- `--dry-run`: chỉ in ra sẽ thay đổi gì.

Lệnh này, theo thứ tự:

1. Chép bộ hook và plugin đã khoá phiên bản vào `.claude/crew/` (kèm `MANIFEST.sha256`).
2. Gộp hook chung và quy tắc cấm vào `.claude/settings.json` (giữ nguyên hook và quy tắc có sẵn của dự án).
3. Tạo `.claude/crew.json`, wrapper `.claude/bin/cc-<role>` và `cc-auto`.
4. Thêm khối hướng dẫn vào `CLAUDE.md`, tạo `TASKS.md`, `QUESTIONS.md`, thêm vào `.gitignore`, `.github/CODEOWNERS`, `.pre-commit-config.yaml`, `.semgrep.yml`, `.github/workflows/verify.yml`.
5. Ghi `.claude/crew.lock.json`; chạy `pre-commit install` nếu máy có pre-commit.

Chạy lại bao nhiêu lần cũng không hỏng. File bị sửa được sao lưu vào `.claude/crew-backup/<thời-điểm>/`. Lệnh in danh sách mọi file đã tạo hoặc sửa. Cấu hình cá nhân và managed settings không bao giờ vào repo dự án.

Sau khi cài, commit và mở Pull Request để leader duyệt (hoặc dùng `--open-pr`). Trên GitHub nên bật: secret scanning, chặn push có secret, bảo vệ nhánh chính, CI bắt buộc, và CODEOWNERS bắt buộc duyệt với `.claude/`.

## Bước 3: kiểm tra

```bash
scripts/setup doctor --project /đường/dẫn/dự-án
```

`doctor` kiểm tra: phiên bản Python, git, Claude Code, công cụ bắt buộc, dấu vân tay bộ hook trong dự án và trong managed, mọi hook ở chế độ "lỗi thì chặn", không có quy tắc "ask", sandbox bật. Nó còn thử thật các thao tác bị cấm (đọc `.env`, `cat .env`, xoá hook, sửa settings, commit `--no-verify`, push main, hook bị xoá); tất cả phải bị chặn. Kết quả `[PASS]`, `[WARN]`, `[FAIL]`; có `FAIL` thì thoát với mã 1. Thêm `--require-managed` để coi việc thiếu managed là lỗi (đây là chế độ `cc-auto` dùng), `--quick` để bỏ qua kiểm tra Claude Code và công cụ phụ.

## Nâng cấp, gỡ, kiểm tra

```bash
# nâng cấp: checkout tag mới của repo này, rồi chạy (qua Pull Request)
scripts/setup project --target /đường/dẫn/dự-án --upgrade 1.1.0
scripts/setup doctor --project /đường/dẫn/dự-án       # luôn chạy lại sau khi cài hoặc nâng cấp

# gỡ phần đã cài, giữ code dự án và bản sao lưu
scripts/setup project --target /đường/dẫn/dự-án --uninstall
```

`--upgrade` yêu cầu bạn đang đứng đúng tag đó (không cài bản mới nhất chưa duyệt). Gỡ không xoá `TASKS.md`, `QUESTIONS.md` và `.claude/crew-backup/`; nếu đã bật pre-commit, chạy thêm `pre-commit uninstall`. Gỡ gói quản trị: `sudo scripts/install-managed --remove`.

[← Về README](../README.md)
