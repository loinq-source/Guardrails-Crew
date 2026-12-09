# Guardrails-Crew

Bộ công cụ giúp cả team dùng Claude Code an toàn. Mỗi người mở Claude Code theo **đúng vai trò** của mình (backend, QA, BA...) và AI chỉ được làm những việc thuộc vai trò đó. Việc nguy hiểm (đọc file bí mật, xoá hàng loạt, push thẳng lên `main`) bị chặn cho mọi người.

Gồm 14 vai trò: 8 vai trò viết code (backend, frontend, mobile, qa, devops, security, dba, lead) và 6 vai trò không viết code (ba, ux, da, doc, pm, cs).

## Cài nhanh (leader)

Chạy trong thư mục dự án cần cài:

```bash
rm -rf ~/.gc && git clone -q -b v1.10.0 --depth 1 https://github.com/loinq-source/Guardrails-Crew ~/.gc && ~/.gc/scripts/install --roles backend,frontend,qa
```

Lệnh này tải đúng bản `v1.10.0`, hỏi bạn cài **local** (vào dự án) hay **public** (vào `~/.claude` của user hiện tại, dùng ở mọi dự án), rồi tự kiểm tra. Đổi `backend,frontend,qa` thành các vai trò team bạn cần. Chi tiết và các tuỳ chọn: [Cài đặt](docs/install.md).

## Kiểm tra phiên bản và cập nhật

```bash
~/.gc/scripts/update --check   # đã cài bản nào, có bản mới không (chỉ xem)
~/.gc/scripts/update           # tự tìm tag mới nhất rồi cập nhật, giữ nguyên vai trò đã cài
```

Trong ứng dụng: `/crew:status` (xem phiên bản) và `/crew:update` (cập nhật). Bản đã cài còn ghi ở trường `version` trong `.claude/crew.lock.json` (local) hoặc `~/.claude/crew.lock.json` (public); `~/.gc/VERSION` chỉ là bản tải về. Thêm `--dry-run` để xem trước. Chi tiết: [Nâng cấp](docs/install.md#nâng-cấp).

## Dùng hằng ngày (thành viên)

```bash
cc-be     # mở Claude Code với vai trò Backend (cc-fe, cc-qa, cc-ba...), gõ trong dự án đã cài
```

Lệnh cài đã tạo sẵn các lệnh `cc-*` trong `~/.local/bin`; nếu thư mục đó chưa nằm trong `PATH`, lệnh cài hỏi một lần có thêm vào `~/.zshrc` giúp không.

Danh sách đầy đủ: [Dùng hằng ngày](docs/usage.md).

## Phòng ban hiện có

`cc-auto` chạy theo phòng ban: bạn giao task cho **trưởng phòng**, trưởng phòng chia việc cho **nhân viên** (các vai trò), kiểm kết quả rồi mở Pull Request cho bạn duyệt. Chi tiết: [Phòng ban](docs/departments.md).

| Mã phòng | Phòng | Nhân viên (vai trò) |
| --- | --- | --- |
| `ky-thuat` | Kỹ thuật | backend, frontend, mobile, qa, devops, security, dba, lead |
| `san-pham` | Sản phẩm | ba, ux, pm |
| `du-lieu` | Dữ liệu | da |
| `tai-lieu` | Tài liệu và hỗ trợ | doc, cs |

```bash
cc-auto              # hỏi chọn phòng ban
cc-auto ky-thuat     # chọn thẳng phòng (thêm --app hoặc --terminal để chọn nơi mở)
cc-auto --all        # mở tất cả phòng đã cài, mỗi phòng một session (cần tmux)
```

Phòng chỉ hiện khi đã cài ít nhất một vai trò của phòng đó.

## Tìm hiểu theo nhu cầu

| Bạn muốn | Đọc |
| --- | --- |
| Cài, nâng cấp, gỡ cài đặt | [docs/install.md](docs/install.md) |
| Mở session, chạy agent tự động, việc leader làm mỗi ngày | [docs/usage.md](docs/usage.md) |
| Chạy agent tự động theo phòng ban, trưởng phòng chia việc | [docs/departments.md](docs/departments.md) |
| Dùng trong ứng dụng (VS Code, desktop) bằng lệnh `/crew:...` | [docs/app.md](docs/app.md) |
| Biết AI bị chặn những gì | [docs/blocked.md](docs/blocked.md) |
| Xem một vai trò được làm gì | [docs/role-guides/](docs/role-guides/README.md) |
| Chỉnh cấu hình | [docs/configuration.md](docs/configuration.md) |
| Sửa lỗi thường gặp | [docs/troubleshooting.md](docs/troubleshooting.md) |
| Sửa chính repo này | [docs/development.md](docs/development.md) |
| Việc đang chờ leader quyết | [docs/QUESTIONS-FOR-LEADER.md](docs/QUESTIONS-FOR-LEADER.md) |
| Lịch sử thay đổi | [CHANGELOG.md](CHANGELOG.md) |
