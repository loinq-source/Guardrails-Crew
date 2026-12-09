# Changelog

## 1.11.0

- Cài theo phòng ban: `scripts/install --dept <mã-phòng>` (`dev`, `product`, `data`, `support`) cài MỘT phòng mỗi lần và có sẵn mọi vai trò của phòng; cài thêm phòng khác thì chạy lại với mã khác (lock ghi `depts`). Bỏ `--roles` và mọi lệnh theo vai trò (`cc-be`, `cc-qa`...); chỉ còn `cc-auto <mã-phòng>` mở một session leader, nhân sự là sub-agent trong bản đồ agent. `cc-auto <vai-trò>` báo lỗi. Bỏ kiểu cài vào `~/.claude` (public) vì `cc-auto` cần dự án: `install` không còn `--scope`; gỡ bản cũ bằng `uninstall --scope public`; `update` bỏ qua bản public kèm hướng dẫn cài lại, và bản cài cũ chỉ ghi vai trò được suy ra phòng ban. Lệnh ứng dụng: `/crew:install <mã-phòng>`; bỏ `/crew:<vai-trò>` và `/crew:off`.
- Mô hình phòng ban đổi: mỗi phòng chỉ có MỘT session leader; nhân sự là sub-agent trong bản đồ agent của session đó (công cụ Agent), không còn mỗi người một tiến trình `claude -p`. Bỏ `crew-dispatch run` và `consult` (nhân sự hỏi nhau bằng SendMessage). Hook `scope-guard` của leader áp quyền đúng vai trò theo `agent_type`; hook `agent-gate` chỉ cho giao việc cho nhân sự của phòng, không cho lồng nhau, đếm trần giao việc và ghi việc chờ đánh giá (mã như `backend-1`). `cc-auto` nạp gộp MCP của phòng; bản app tự ghi agent, hook và MCP vào worktree. Thêm `crew-dispatch members` và `mcp`. Chưa thử trên Claude Code thật.

## 1.10.0

- Nhân viên làm xong BẮT BUỘC gửi leader: báo cáo bàn giao kèm đề xuất tối ưu (trong chỉ dẫn của nhân viên), mỗi nhánh được ghi "chờ đánh giá". Leader phải chạy `crew-dispatch review <nhánh> <dat|khong-dat> "<lý do + đề xuất tối ưu>"` cho từng nhánh (nhận xét tối thiểu 20 ký tự); còn nhánh chưa đánh giá thì hook chặn `git merge` và `gh pr create` của leader. `crew-dispatch pending` liệt kê nhánh còn chờ. Nhân viên không tự đánh giá được.

- Chế độ toàn quyền cho `cc-auto` và nhân sự: lúc cài hiện điều khoản rủi ro, gõ `dong y` (hoặc `--accept-risk`; `--no-bypass` để bỏ qua) thì ghi `~/.claude/crew-risk-accepted`. Từ đó leader và nhân sự chạy `--permission-mode bypassPermissions`, đọc/ghi ngoài thư mục dự án và dùng MCP (ví dụ QA dùng Playwright thử web dự án) không bị hỏi quyền. Hook vẫn chặn: file và lệnh lấy bí mật (`.env`, `.ssh`, `.aws`, Keychain, hồ sơ trình duyệt, `security`, `gh auth token`, `op`, `aws configure get`...), xoá đệ quy, force push, merge PR, push main. Chưa đồng ý thì giữ chế độ `auto` như cũ. `claude` thường không bị ảnh hưởng. Thu hồi bằng cách xoá file xác nhận. Chưa thử trên Claude Code thật.

## 1.9.0

- Siết hook sau rà soát: chặn `gh pr merge` kể cả khi có cờ toàn cục (`gh -R o/r pr merge`) và `gh api .../pulls/N/merge`; `git push --follow-tags` bị chặn với trưởng phòng; `sql-guard` quét cả thân khối `$$...$$`, chuỗi sau `EXECUTE` và không bị `'--'` trong chuỗi che; chỉ quét công cụ MCP của database. `crew-dispatch run` từ chối nhân viên ngoài phòng của leader; `consult` dùng được cả với nhân viên của leader được nhờ; `cc-auto --all` chạy được từ trong tmux; gỡ cài đặt xoá cả `crew-dispatch`; lỗi cài gói quản trị chỉ cảnh báo, vẫn tạo lệnh `cc-*`.

- Phòng ban: nhân viên cùng phòng hỏi nhau qua `crew-dispatch consult` (chỉ trả lời, chỉ trong phòng, không hỏi nối tiếp). Leader trả việc không đạt cho nhân viên làm lại (2 vòng); vẫn không đạt thì đề xuất phương án khác và nhân viên làm lại từ đầu (tối đa 2 phương án mới), rồi gửi kết quả tốt nhất kèm BOARD.md cho người dùng.
- Lệnh cài tự cài công cụ còn thiếu (gitleaks, ruff, actionlint, zizmor, semgrep, pre-commit, tmux, gh) bằng Homebrew, hoặc pipx/pip và apt/dnf; `--no-tools` để bỏ qua. Câu hỏi cài gói quản trị đổi mặc định thành Y.
- `cc-auto <mã-phòng>` hỏi mở bằng ứng dụng Claude (mặc định) hay terminal; `--app`/`--terminal` chọn sẵn. Bản app tạo worktree riêng và mở `claude://code/new` với chỉ dẫn trưởng phòng điền sẵn (ứng dụng không cho tạo dự án/nhiều session bằng liên kết; chưa thử trên ứng dụng thật).
- Sửa lỗi: mẫu quyền `allowed-tools` của các skill `/crew:*` không khớp lệnh có dấu `"` quanh đường dẫn nên bị đòi xác nhận và không chạy được trong ứng dụng.
- `cc-auto`: bỏ `--dev` và `--ndv` (gõ sẽ báo lỗi); chọn thẳng phòng bằng `cc-auto <mã-phòng>`, `cc-auto --all` mở mỗi phòng ban đã cài một session trưởng phòng riêng (tmux). Trường `group` trong `scope.json` được bỏ.
- Phòng ban và trưởng phòng: `cc-auto` (không đối số, trên terminal) hỏi chọn phòng ban rồi mở trưởng phòng; `cc-auto <mã-phòng>` chọn thẳng. Trưởng phòng nhận task, giao nhân viên qua `crew-dispatch run` (mỗi nhân viên một worktree riêng, đúng quyền vai trò), kiểm kết quả, mở Pull Request để người dùng duyệt; các trưởng phòng trao đổi với nhau qua `crew-dispatch ask` (một cấp). Có `departments.json` (4 phòng) và plugin `dept-leader`. Xem `docs/departments.md`; chưa thử trên Claude Code thật.

- Sửa lỗi: sau `update`, danh mục `guardrails-crew` trong Claude Code bị trỏ vào thư mục tạm `~/.gc.new` (đã bị đổi tên) nên plugin `crew` báo `failed to load` và lệnh `/crew:*` không hiện. Giờ `update` chỉ đăng ký sau khi bản mới nằm đúng ở `~/.gc`, và tự đăng ký lại nếu danh mục đang trỏ sai chỗ.

- `/crew:auto` trong ứng dụng: kiểm tra điều kiện chạy agent tự động và in lệnh `cc-auto` cần chạy trong terminal (không tự mở agent từ khung chat).
- `sql-guard` được nối vào hook chung ngay trong bản sinh (`build-roles.py`), không chỉ là file rời.

- Hook chung `sql-guard` cho **mọi** vai trò (trước đây chỉ vai trò DBA): chặn `DROP` mọi loại, `TRUNCATE`, `DELETE`/`UPDATE` không `WHERE` hoặc `WHERE` luôn đúng (`1=1`, `true`, `IS NOT NULL`), `GRANT`/`REVOKE`/`ALTER ROLE`, `COPY ... PROGRAM`, đọc/ghi file từ phía DB, `FLUSHALL`, MongoDB `deleteMany({})`/`drop()`; nhận cả lệnh bọc `docker exec`/`kubectl exec`, client mongosh/redis-cli. Hook `block-destructive-sql` của vai trò DBA được gỡ vì trùng.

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
