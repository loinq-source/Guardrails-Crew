# Guardrails-Crew

Bộ plugin Claude Code theo vai trò, kèm lớp bảo vệ chung. Mỗi thành viên mở Claude Code theo đúng vai trò của mình và chỉ có hook, skill, subagent, quyền của vai trò đó. Mọi session luôn có thêm lớp bảo vệ chung mà không ai tắt được.

- **Lớp chung** (`plugins/common`): chặn file nhạy cảm, đường dẫn ngoài project, lệnh phá huỷ, sửa cấu hình agent; quét secret; ghi nhật ký audit; cổng kiểm tra trước mỗi commit; giữ agent tự động làm việc liên tục.
- **14 role**, mỗi role một plugin `plugins/role-<role>`: 8 role viết code (backend, frontend, mobile, qa, devops, security, dba, lead) và 6 role không viết code (ba, ux, da, doc, pm, cs).
- **Gói quản trị** (`managed/`): managed settings và hook bắt buộc cho máy chạy agent.
- **Script cài đặt**: `setup`, `install-managed`, `doctor`, `uninstall`.

Nguyên tắc: mọi thao tác chỉ có hai trạng thái, được phép sẵn hoặc bị cấm. Không có bước "hỏi người dùng", vì agent chạy không người trực. Việc cần người quyết thì agent ghi vào `QUESTIONS.md` rồi chuyển sang việc khác.

## Mục lục

1. [Yêu cầu](#1-yêu-cầu)
2. [Cài đặt (leader)](#2-cài-đặt-leader)
3. [Dùng hằng ngày (thành viên)](#3-dùng-hằng-ngày-thành-viên)
4. [Chạy agent tự động](#4-chạy-agent-tự-động)
5. [Những gì bị chặn](#5-những-gì-bị-chặn)
6. [Việc của leader hằng ngày](#6-việc-của-leader-hằng-ngày)
7. [Cấu hình](#7-cấu-hình)
8. [Nâng cấp, gỡ, kiểm tra](#8-nâng-cấp-gỡ-kiểm-tra)
9. [Xử lý sự cố](#9-xử-lý-sự-cố)
10. [Phát triển repo này](#10-phát-triển-repo-này)
11. [Tài liệu khác](#11-tài-liệu-khác)

## 1. Yêu cầu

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

## 2. Cài đặt (leader)

Luôn cài từ **bản clone đúng tag** của repo này (ví dụ `git clone --branch v1.0.0 ...`). Script không tải gì từ internet, không đọc hay tạo secret, không đụng file `.env`.

### Bước 1: cài gói quản trị (một lần cho mỗi máy hoặc image chạy agent)

```bash
sudo scripts/setup admin --dry-run   # xem trước
sudo scripts/setup admin             # cài
```

Mặc định cài vào `/Library/Application Support/ClaudeCode` (macOS) hoặc `/etc/claude-code` (Linux). Kết quả: `managed-settings.json` (quy tắc cấm về secret và môi trường prod, sandbox bắt buộc, tắt chế độ bỏ qua quyền), các hook bắt buộc (guard, sensitive-read-block, config-watch, integrity-check, audit-log), dấu vân tay bộ hook (`MANIFEST.sha256`, `FINGERPRINT`), tất cả đặt chỉ đọc. Trong container, gắn thư mục này ở chế độ chỉ đọc và chạy agent bằng user không phải root. Dùng `--dir DIR` nếu muốn cài vào thư mục khác, `--remove` để gỡ.

### Bước 2: cài vào dự án (một lần cho mỗi repo)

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

### Bước 3: kiểm tra

```bash
scripts/setup doctor --project /đường/dẫn/dự-án
```

`doctor` kiểm tra: phiên bản Python, git, Claude Code, công cụ bắt buộc, dấu vân tay bộ hook trong dự án và trong managed, mọi hook ở chế độ "lỗi thì chặn", không có quy tắc "ask", sandbox bật. Nó còn thử thật các thao tác bị cấm (đọc `.env`, `cat .env`, xoá hook, sửa settings, commit `--no-verify`, push main, hook bị xoá); tất cả phải bị chặn. Kết quả `[PASS]`, `[WARN]`, `[FAIL]`; có `FAIL` thì thoát với mã 1. Thêm `--require-managed` để coi việc thiếu managed là lỗi (đây là chế độ `cc-auto` dùng), `--quick` để bỏ qua kiểm tra Claude Code và công cụ phụ.

## 3. Dùng hằng ngày (thành viên)

Mở dự án đã cài, thêm wrapper vào `PATH` một lần:

```bash
export PATH="$PWD/.claude/bin:$PATH"
```

Mở Claude Code theo vai trò của bạn:

| Vai trò | Lệnh | Vai trò | Lệnh |
| --- | --- | --- | --- |
| Backend | `cc-be` | BA / Product Owner | `cc-ba` |
| Frontend | `cc-fe` | UI/UX Designer | `cc-ux` |
| Mobile | `cc-mb` | Data analyst | `cc-da` |
| QA / Tester | `cc-qa` | Tech writer | `cc-doc` |
| DevOps / SRE | `cc-ops` | PM / Scrum master | `cc-pm` |
| Security | `cc-sec` | Support / CS | `cc-cs` |
| DBA / Data engineer | `cc-db` | Tech lead / Reviewer | `cc-lead` |

Mỗi lệnh mở Claude Code kèm đúng plugin và bảng quyền của role, đặt tên session theo role. Tắt session là hết hiệu lực, không ảnh hưởng session khác. Tham số thêm được chuyển thẳng cho `claude`, ví dụ `cc-be --resume`.

Cách khác: trong Claude Code, `/plugin marketplace add <org>/guardrails-crew` rồi `/plugin install role-backend@guardrails-crew`.

**Trong session:**

- Gõ `/` chỉ thấy skill của role bạn (gọi dạng `/role-backend:new-endpoint`) và `/verify`.
- Gõ `/hooks` để xem hook đang chạy, `/permissions` để xem quyền hiệu lực.
- Chỉ được ghi trong vùng scope của role (bảng ở [hướng dẫn từng role](docs/role-guides/README.md)). Ngoài scope chỉ được đọc hoặc bị cấm hẳn.
- Trước khi commit, chạy `/verify`; cổng `verify-before-commit` sẽ chạy lại toàn bộ kiểm tra và chặn commit chưa đạt.
- Việc cần người quyết (cần đọc file nhạy cảm, yêu cầu mơ hồ, xoá dữ liệu, cần sửa ngoài scope): ghi vào `QUESTIONS.md` gồm cần gì, cho việc nào, vì sao. Không dán secret vào prompt: hook sẽ chặn prompt chứa API key, token, mật khẩu.
- Cần cấu hình thì đọc `.env.example`, không đọc `.env`. Test chạy bằng giá trị giả.

## 4. Chạy agent tự động

Agent tự lấy việc trong `TASKS.md`, tự sửa, tự commit và mở Pull Request. Chạy trên máy hoặc container dành riêng (không phải laptop cá nhân), bằng user không phải root, sau khi đã cài gói quản trị.

1. Leader viết việc vào `TASKS.md` (mỗi việc một dòng `- [ ] ...`). Việc mơ hồ hoặc rủi ro cao (xoá dữ liệu, đổi hạ tầng) không giao cho agent.
2. Mở session tự động:

   ```bash
   cc-auto            # chỉ lớp chung
   cc-auto backend    # kèm role backend
   ```

   `cc-auto` chạy `doctor` trước (không đạt thì không chạy), bật `GUARDRAILS_AUTO=1`, tạo worktree mới `auto-<ngày-giờ>`, bật chế độ quyền "auto" và đặt tên session. Không dùng chế độ bỏ qua toàn bộ quyền.
3. Giao việc: *"Làm lần lượt các việc trong TASKS.md theo quy trình trong CLAUDE.md"*.

Vòng làm việc của agent:

1. Lấy việc `- [ ]` đầu tiên trong `TASKS.md`.
2. Code trên nhánh `agent/<tên-việc>`; hook lint chạy sau mỗi lần sửa.
3. Chạy `/verify`, còn lỗi thì sửa tiếp.
4. `git add` đúng file rồi `git commit`; hook `verify-before-commit` kiểm tra lại, chưa đạt thì chặn và trả lỗi.
5. Đánh dấu `- [x]`, push lên nhánh `agent/*`, mở Pull Request. Không merge, không push lên main.
6. Hook `continue-backlog` thấy còn việc (hoặc còn thay đổi chưa commit) thì không cho dừng.

Agent dừng khi: hết việc; có file `STOP_AGENT` ở gốc worktree; bị chặn liên tiếp quá ngưỡng (mặc định 5 lần); có sự cố (cố đụng vào hook hoặc cấu hình); bộ hook sai dấu vân tay. Claude Code tự ngắt nếu bị giữ lại 8 lần liên tiếp mà không làm thao tác nào. Dừng chủ động: tạo file `STOP_AGENT` hoặc bấm Esc. Gói claude.ai có thể tự chờ và làm tiếp khi hạn mức reset nếu máy còn thức; nếu trả tiền theo API thì đặt trần chi phí cho mỗi lần chạy.

## 5. Những gì bị chặn

Lớp chung, áp dụng cho mọi role:

| Nhóm | Bị chặn |
| --- | --- |
| File nhạy cảm | Đọc khoá SSH, credential cloud, Kubernetes, file trạng thái Terraform (`*.tfstate`, `*.tfvars`), `.env*` (trừ `.env.example`), thư mục `secrets/`, chứng chỉ và khoá riêng. Chặn cả khi đọc qua `cat`, `source`, chuyển hướng, glob, `$(...)`, `bash -c`, `python -c` |
| Ghi | Sửa hoặc tạo file môi trường; sửa `.claude/`, `.mcp.json`, `.git/`, `.pre-commit-config.yaml`, `CODEOWNERS` (tính là sự cố) |
| Phạm vi | Đường dẫn ngoài project (kể cả symlink thoát ra ngoài) |
| Phá huỷ | `rm -r`, `find -delete`, `git push --force`, `git reset --hard`, `git clean -f`, `git commit --no-verify` (kể cả `-n`, `-nm`), đổi `core.hooksPath`, `SKIP=`/`HUSKY=` |
| Mạng | Tải và chạy script lạ (`curl ... \| sh`, `bash <(curl ...)`) |
| Môi trường | In toàn bộ biến môi trường (`env`, `printenv`, `export -p`, `os.environ`) |
| Git và GitHub | Push lên main/master/release/develop; chế độ tự động chỉ push `agent/*`; `gh pr merge` (người bấm merge là leader) |
| Tự gỡ luật | Sửa hay xoá hook, đặt `GUARDRAILS_*`, `pre-commit uninstall` |

Cổng `verify-before-commit`, theo thứ tự, chặn khi: dùng tuỳ chọn bỏ qua kiểm tra; đang ở nhánh chính (hoặc ngoài `agent/*` ở chế độ tự động); không có file nào được chọn hoặc có file nhạy cảm; Gitleaks thấy secret; backend có thay đổi mà Ruff hoặc test không đạt; frontend có thay đổi mà lint hoặc test không đạt; workflow có thay đổi mà actionlint hoặc zizmor không đạt.

Hook lỗi hoặc script bị xoá thì thao tác vẫn bị chặn: mọi lệnh hook đều kết thúc bằng `|| exit 2`. Bảng quyền riêng của từng role (vùng ghi, vùng cấm đọc, lệnh được phép) nằm ở [hướng dẫn từng role](docs/role-guides/README.md) và `plugins/role-<role>/scope.json`.

Giới hạn cần biết: chặn đọc file nhạy cảm qua Bash là heuristic, không chặn được mọi cách (ví dụ ghép chuỗi tên file trong mã). Vì vậy secret thật của staging và prod luôn để ngoài workspace, `.env` trên máy dev chỉ chứa giá trị dev, và sandbox bắt buộc.

## 6. Việc của leader hằng ngày

| Việc | Cách làm | Tần suất |
| --- | --- | --- |
| Giao việc | Duyệt `TASKS.md` trước khi agent chạy | Hằng ngày |
| Xử lý hàng đợi câu hỏi | Đọc `QUESTIONS.md`: cung cấp giá trị giả hoặc đã làm sạch, tự làm phần đó, hoặc huỷ việc. Không mở quyền đọc secret cho agent | Hằng ngày |
| Review và merge | Review Pull Request của agent; chỉ leader hoặc người được giao mới merge | Hằng ngày |
| Giám sát | Đọc `.claude/crew-state/audit.jsonl` (mọi lệnh và file Claude đã đụng tới, các lần bị chặn); chú ý lần cố đọc file nhạy cảm, bị chặn nhiều, chi phí tăng | Hằng tuần |
| Quản lý cấu hình | Mọi thay đổi quyền, hook, role đi qua Pull Request leader duyệt (CODEOWNERS) | Khi có thay đổi |
| Danh tính và secret | Tài khoản bot GitHub riêng với token quyền tối thiểu (chỉ push nhánh `agent/*`, hết hạn ngắn); secret để trong secret manager | Hằng tháng |

Thông báo cho leader: mọi sự kiện (câu hỏi mới, agent dừng, sự cố, lệch dấu vân tay) được ghi vào `.claude/crew-state/notifications.log`. Đặt `GUARDRAILS_NOTIFY_WEBHOOK` (URL https của Slack incoming webhook) để gửi thêm lên Slack.

## 7. Cấu hình

**`.claude/crew.json`** (trong dự án, sửa qua Pull Request):

```json
{
  "layout": { "backend": "backend", "frontend": "frontend", "mobile": "mobile" },
  "protected_branches": ["main", "master", "release", "develop"],
  "max_consecutive_blocks": 5,
  "verify": { "backend_test": [["python3", "-m", "pytest", "-q", "backend"]] }
}
```

- `layout`: tên thư mục backend, frontend, mobile nếu khác mặc định.
- `protected_branches`: nhánh cấm commit và push.
- `max_consecutive_blocks`: ngưỡng bị chặn liên tiếp thì agent dừng hẳn (chỉ chế độ tự động).
- `verify`: ghi đè lệnh kiểm tra của cổng (`backend_lint`, `backend_test`, `frontend_lint`, `frontend_test`, `workflow_lint`); `{backend}` và `{frontend}` được thay bằng tên thư mục.

**Biến môi trường:**

| Biến | Tác dụng |
| --- | --- |
| `GUARDRAILS_AUTO=1` | Chế độ tự động (`cc-auto` tự đặt; agent không đổi được) |
| `GUARDRAILS_MAX_BLOCKS` | Ghi đè ngưỡng bị chặn liên tiếp |
| `GUARDRAILS_NOTIFY_WEBHOOK` | URL Slack incoming webhook (https) |
| `GUARDRAILS_MANAGED_DIR` | Thư mục managed nếu không dùng đường dẫn mặc định |
| `GUARDRAILS_EXTRA_ALLOWED` | Thư mục ngoài project được phép đọc (cách nhau bằng `:`) |
| `GUARDRAILS_CMD_<CÔNG-CỤ>` | Ghi đè lệnh công cụ (`RUFF`, `PYTEST`, `GITLEAKS`, `ACTIONLINT`...), dùng khi công cụ nằm chỗ đặc biệt |
| `CLAUDE_BIN` | Đường dẫn tới `claude` nếu không có trong `PATH` |
| `GITHUB_MCP_TOKEN`, `DEV_DB_READONLY_URL` | Token GitHub (chỉ đọc) và URL DB dev chỉ đọc cho MCP của role; để trong môi trường của máy/bot, không để vào repo |

**Skill ngữ cảnh công ty** (`backend-conventions`, `api-style-guide`, `error-codes`, `company-design-system`, `deploy-process`, `security-policy`, `schema-guide`...) hiện là khung rỗng trong `plugins/role-*/skills/`. Người giỏi nhất mỗi mảng điền nội dung qua Pull Request; chưa điền thì Claude nói rõ là chưa có chuẩn thay vì tự bịa.

## 8. Nâng cấp, gỡ, kiểm tra

```bash
# nâng cấp: checkout tag mới của repo này, rồi chạy (qua Pull Request)
scripts/setup project --target /đường/dẫn/dự-án --upgrade 1.1.0
scripts/setup doctor --project /đường/dẫn/dự-án       # luôn chạy lại sau khi cài hoặc nâng cấp

# gỡ phần đã cài, giữ code dự án và bản sao lưu
scripts/setup project --target /đường/dẫn/dự-án --uninstall
```

`--upgrade` yêu cầu bạn đang đứng đúng tag đó (không cài bản mới nhất chưa duyệt). Gỡ không xoá `TASKS.md`, `QUESTIONS.md` và `.claude/crew-backup/`; nếu đã bật pre-commit, chạy thêm `pre-commit uninstall`. Gỡ gói quản trị: `sudo scripts/install-managed --remove`.

## 9. Xử lý sự cố

| Triệu chứng | Nguyên nhân và cách xử lý |
| --- | --- |
| Mọi commit bị chặn, thông báo "chưa cài gitleaks" (hoặc ruff, actionlint...) | Công cụ bắt buộc chưa có trong `PATH` của user chạy agent. Cài rồi chạy lại `doctor` |
| `cc-auto` từ chối chạy | `doctor` không đạt (thường thiếu managed hoặc lệch dấu vân tay). Chạy `setup doctor --require-managed` xem mục `FAIL` |
| Agent báo "đã bị dừng (halt)" | Bị chặn liên tiếp quá ngưỡng, có sự cố, hoặc lệch dấu vân tay. Đọc `.claude/crew-state/halt` và `audit.jsonl` để biết lý do. Xử lý xong thì xoá `halt` và `blocks.json` trong `.claude/crew-state/` rồi mở lại session |
| Lệch dấu vân tay bộ hook | File hook bị sửa hoặc xoá. Chạy lại `setup project ...` (hoặc `install-managed` cho managed) từ clone đúng tag, kiểm tra vì sao nó bị đổi |
| Agent bị chặn khi cần đọc `.env` | Đúng thiết kế. Agent ghi câu hỏi vào `QUESTIONS.md`; leader cung cấp giá trị giả hoặc tự làm phần đó |
| Muốn thêm quyền cho một role | Sửa `scripts/dev/roles_data.py` (hoặc `roles_data_nocode.py`), chạy `build-roles.py`, mở Pull Request cho leader duyệt. Không sửa tay file sinh ra |

Lưu ý: tên một số khoá cấu hình Claude Code (sandbox, `ConfigChange`, `--worktree`, `--permission-mode auto`, `updatedMCPToolOutput`) tuỳ phiên bản. Chạy thử trên một máy agent thật trước khi triển khai rộng; các điểm còn chờ leader quyết nằm ở [QUESTIONS-FOR-LEADER.md](docs/QUESTIONS-FOR-LEADER.md).

## 10. Phát triển repo này

```bash
python3 scripts/dev/build-roles.py           # sinh lại plugin từ scripts/dev/roles_data*.py
python3 scripts/dev/build-roles.py --check   # báo file sinh ra bị lệch (CI dùng)
python3 -m unittest discover -s tests        # toàn bộ test hook, setup, fail-closed
```

Cần các công cụ ở mục 1 trong `PATH` khi chạy test (test dùng gitleaks thật). Quy ước:

- `plugins/_shared/hooks/lib/guardlib.py` là bản gốc duy nhất của thư viện hook; `build-roles.py` chép vào `hooks/lib/` của từng plugin.
- Dữ liệu role ở `scripts/dev/roles_data.py` (8 role có code) và `scripts/dev/roles_data_nocode.py` (6 role không code). Không sửa tay file sinh ra.
- Mọi hook mới phải có test chặn và test cho qua trong `tests/`, và lệnh trong `hooks.json` phải kết thúc bằng `|| exit 2`.
- Skill cộng đồng chép nguyên bản vào `plugins/role-*/skills/<tên>/` kèm `PROVENANCE.md` (khoá commit, mapping ở `scripts/dev/community_skills.py`); không cài thẳng bản mới nhất.
- Mọi GitHub Action và `rev` pre-commit khoá theo commit SHA; không đưa secret, token hay dữ liệu thật vào repo.
- Phát hành: gắn tag phiên bản, dự án luôn cài theo tag cụ thể.

## 11. Tài liệu khác

- [Hướng dẫn từng role](docs/role-guides/README.md): scope, hook, skill, subagent, cách kiểm tra của 14 role
- [Câu hỏi cho leader](docs/QUESTIONS-FOR-LEADER.md): các điểm kế hoạch chưa nói rõ và lựa chọn đang áp dụng
- [Nhật ký thay đổi](CHANGELOG.md)
