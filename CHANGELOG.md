# Changelog

## 1.8.0

- `scripts/install` và `scripts/update` tự đăng ký danh mục `guardrails-crew` (từ bản clone đúng tag) và cài plugin `crew` qua `claude plugin`, để lệnh `/crew:*` hiện trong ứng dụng mà không cần gõ `/plugin ...` tay. Trên terminal hỏi `[Y/n]` (Enter là đồng ý); không có người ngồi máy thì làm luôn; `--no-app` để bỏ qua. Chỉ cài plugin `crew`; plugin vai trò vẫn do `/crew:<vai trò>` bật cho từng dự án.

## 1.7.0

- Cài xong là gõ lệnh được ngay: `scripts/install` tạo `cc-be`, `cc-qa`, `cc-auto`... trong `~/.local/bin` (tự tìm bản cài từ thư mục hiện tại đi lên, rồi tới `~/.claude`), không cần `export PATH` mỗi dự án. Chưa có `~/.local/bin` trong `PATH` thì hỏi một lần có thêm vào `~/.zshrc` không (chỉ khi chạy trên terminal và bạn đồng ý). Không ghi đè file trùng tên không phải của mình.
- Cài local trên terminal: hỏi luôn có cài gói quản trị (sudo) không để dùng được `cc-auto` ngay; mặc định là không, và không bao giờ tự chạy sudo khi không có người trả lời.

## 1.6.0

- `cc-auto --all|--dev|--ndv`: mở mỗi vai trò đã cài một session tự động riêng trong tmux (worktree riêng, quyền hẹp theo vai trò). `scope.json` của vai trò có thêm trường `group` (`dev` hoặc `ndv`).

- `setup` cảnh báo ngay khi dự án có sẵn quy tắc `permissions.ask` (giữ nguyên, không tự sửa); `doctor` nói rõ mục FAIL này do file của dự án và cách xử lý. Thêm mục tương ứng trong `docs/troubleshooting.md`.

## 1.5.0

- `scripts/update` (và `/crew:update` trong ứng dụng): tự tìm tag `vX.Y.Z` mới nhất, cập nhật cả bản local và public giữ nguyên vai trò đã cài; có `--check`, `--dry-run`; không hạ phiên bản.

## 1.4.0

- Plugin `crew`: lệnh `/crew:*` dùng được trong ứng dụng (VS Code, desktop): `status`, `install`, `uninstall`, `doctor`, `off` và `/crew:<vai trò>` (be, fe, qa, ba...) để bật vai trò cho dự án. Chưa thử trong ứng dụng thật; xem `docs/app.md`.

## 1.3.0

- Lệnh cài nhanh bắt đầu bằng `rm -rf ~/.gc` để chạy lại hoặc nâng cấp không bị lỗi "destination path already exists".
- `scripts/uninstall` gỡ bằng một lệnh: hỏi local hay public (`--scope`), `--admin` gỡ cả gói quản trị, `--dry-run` xem trước.

## 1.2.0

- `scripts/install` hỏi kiểu cài: local (vào dự án) hoặc public (vào `~/.claude` của user hiện tại, qua `setup user`); `doctor` hiểu kiểu public.
- Viết lại toàn bộ tài liệu cho dễ đọc: README gọn, mỗi chủ đề một trang trong `docs/`, 14 hướng dẫn vai trò cùng một mẫu, trang câu hỏi cho leader chia thành "cần bạn quyết" và "đã chọn sẵn".
- Lệnh cài nhanh rút gọn: `git clone -q -b v1.1.0 --depth 1 <URL> ~/.gc && ~/.gc/scripts/install --roles ...`.

## 1.1.0

- Thêm 6 role nhóm không viết code: `role-ba`, `role-ux`, `role-da`, `role-doc`, `role-pm`, `role-cs` (hook, skill, subagent, scope).
- Hook mới: `docs-only-guard`, `token-validate`, `readonly-sql-guard`, `link-check`, `pii-guard`.
- Launcher `scripts/cc` và hướng dẫn từng role.
- Làm dày 42 skill tự viết (đầu vào, mẫu đầu ra, checklist, ví dụ, lỗi thường gặp) từ `scripts/dev/skill_extras/`.
- Nạp 16 skill cộng đồng vào `vendor/community/` (ghim commit, `PROVENANCE.md`, chỉ file văn bản), phân role ở `scripts/dev/community_skills.py`.
- Thêm `scripts/install`: cài bằng một lệnh (clone đúng tag, `setup project`, `doctor`; `--admin` thêm gói quản trị).
