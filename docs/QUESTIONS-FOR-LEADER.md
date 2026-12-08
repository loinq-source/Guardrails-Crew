# Câu hỏi cho leader

## Nhóm role không viết code (ba, ux, da, doc, pm, cs)

Những chỗ kế hoạch chưa nói rõ hoặc cần xác nhận. Bản dựng đang theo lựa chọn ghi ở cột "Đang làm".

| # | Vấn đề | Đang làm | Cần leader |
| --- | --- | --- | --- |
| 1 | Tên plugin: kế hoạch ví dụ `role-backend` nhưng alias là `cc-be` | Role nhóm này đặt theo alias: `role-ba`, `role-ux`, `role-da`, `role-doc`, `role-pm`, `role-cs` | Chốt một quy ước chung cho cả 14 role |
| 2 | UX và Data analyst có vùng ghi nhưng bảng chỉ liệt kê hook `token-validate` / `readonly-sql-guard`, không có hook chặn ghi ngoài vùng | Thêm `readonly-guard` (đọc `scope.json`) cho hai role này | Đồng ý, hay muốn hook tên riêng (kiểu `qa-scope-guard`)? |
| 3 | Lệnh Bash được phép của UX, Data analyst, Tech writer, PM (kế hoạch chỉ nêu rõ cho BA và CS) | Áp dụng nguyên tắc chung của nhóm: chỉ lệnh xem lịch sử git; SQL đi qua MCP kho dữ liệu | Có lệnh nào cần thêm (vd. build tài liệu, lint token)? |
| 4 | "Dữ liệu khách hàng thô" (CS) và "bảng dữ liệu cá nhân chưa ẩn danh" (DA) chưa có định nghĩa | CS/DA cấm đọc theo quy ước thư mục (`data/raw/**`, `**/pii/**`, `*.csv`...); `readonly-sql-guard` cấm bảng có token `pii` | Quy ước tên thư mục/bảng thật của công ty (`da_deny_tables` trong `.claude/crew.json`, `deny_read` trong `scope.json`) |
| 5 | Tên MCP server (Figma, Playwright, kho dữ liệu, Jira, Linear, helpdesk) | Subagent dùng `mcp__figma`, `mcp__playwright`, `mcp__warehouse`, `mcp__jira`, `mcp__linear`, `mcp__helpdesk`; `readonly-sql-guard` nhận diện MCP kho dữ liệu theo tên chứa bigquery/postgres/snowflake/... | Tên server thật khi cài; `doctor` nên kiểm tra |
| 5b | MCP của role không code | Đã cấu hình `plugins/role-ux/.mcp.json` (figma, playwright) và `role-doc/.mcp.json` (github chỉ đọc, token `GITHUB_MCP_TOKEN` từ biến môi trường). Chưa cấu hình: Jira/Linear/Confluence/Notion (BA, PM), kho dữ liệu chỉ đọc (DA), helpdesk (CS) vì chưa biết công ty dùng cái nào | Chọn hệ thống, cấp tài khoản chỉ đọc, đưa tên server và endpoint; subagent đã đặt tên `mcp__jira`, `mcp__linear`, `mcp__warehouse`, `mcp__helpdesk` chờ khớp |
| 6 | `pii-guard` chạy sau khi công cụ đã trả kết quả, nên không thể gỡ dữ liệu khỏi ngữ cảnh | MCP: thay kết quả bằng bản đã che (`updatedMCPToolOutput`); công cụ khác: chặn kèm bản đã che. Lớp chính là cấm đọc dữ liệu thô ở `deny_read` | Xác nhận trên bản Claude Code đang dùng rằng `updatedMCPToolOutput` có hiệu lực (cần kiểm tay, không test tự động được) |
| 7 | `settings.json` trong plugin: Claude Code chỉ chắc chắn đọc một số khoá | Quyền ghi được thực thi bằng hook + `scope.json`; `settings.json` được nạp qua `--settings` trong `scripts/cc` | Quy trình `setup` dự án cần đưa phần `permissions` này vào cấu hình project |
| 8 | Skill ngữ cảnh công ty (`company-design-system`, `visual-qa`, `story-template`, `definition-of-done`, `metric-definitions`, `schema-guide`, `docs-style-guide`, `glossary`) | Tạo khung rỗng, yêu cầu Claude nói rõ "chưa có chuẩn" thay vì bịa | Giao người giỏi nhất mỗi mảng điền |
| 9 | Skill cộng đồng cho UX, DA, Doc (`frontend-design`, `web-design-guidelines`, `analyze`, `write-query`, `validate-data`, `docx`) | Đã chép vào `vendor/community/`, ghim commit, chỉ file văn bản; chưa có người review từng skill | Người review; chọn có giữ `docx` không (bản cộng đồng, không có script đi kèm) |
| 10 | Tech writer ghi `docs/**`; changelog hướng người dùng đặt ở `docs/changelog.md`, còn `CHANGELOG.md` gốc thuộc tech lead | Theo cách đó | Xác nhận |
| 11 | `link-check` chỉ kiểm link nội bộ (agent không có mạng ra ngoài) | Link http(s) bỏ qua | Có cần kiểm link ngoài ở CI không? |
| 12 | `readonly-sql-guard` bắt buộc `LIMIT` ở cuối cả câu aggregate (`count(*)`) | Có, trần 1000 (`max_rows` chỉnh được) | Trần phù hợp |

## Chưa thuộc phạm vi lần này

Lớp chung (`common`), 8 role kỹ thuật, `setup`/`install-managed`/`doctor`/`uninstall` và managed settings do phần việc có code đảm nhiệm (câu hỏi ở mục cuối). Các hook của 6 role này dựa vào `guardlib.py` dùng chung; chúng không thay thế lớp `common/guard`.

## Nhóm role có code và lớp chung

Tài liệu kế hoạch chưa nói rõ các điểm dưới đây. Bộ agent đã chọn phương án an toàn hơn (ghi ở cột "Đang làm"); leader quyết thì sửa qua Pull Request.

| # | Câu hỏi | Đang làm | Ảnh hưởng |
| --- | --- | --- | --- |
| 1 | Hook `guard` mô tả là "hỏi trước khi sửa file được bảo vệ", nhưng nguyên tắc là không có bước hỏi. | Không hỏi: sửa `.claude/`, `.mcp.json`, `.git/`, `.pre-commit-config.yaml`, `CODEOWNERS` bị từ chối và tính là sự cố (agent tự động dừng, báo leader). | Leader tự sửa các file này qua PR. |
| 2 | "Sửa hoặc tạo file môi trường" bị cấm. Có cho sửa `.env.example` không? | Không: mọi `.env*` đều cấm ghi, `.env.example` chỉ được đọc. | Cập nhật `.env.example` do leader hoặc người được giao làm. |
| 3 | Role QA được ghi "file test nằm cạnh code" nhưng chưa nói dạng tên nào. | Cho `tests/**`, `e2e/**`, `**/*.test.*`, `**/*.spec.*`, `**/test_*.py`, `**/*_test.py`, `**/__tests__/**`, `**/conftest.py`. | Thêm hoặc bớt mẫu trong `plugins/role-qa/scope.json`. |
| 4 | Hook `scope-guard` (chặn ghi ngoài scope) không có tên trong bảng hook của 7 role. | Thêm vào Backend, Frontend, Mobile, DevOps, DBA (và dùng `readonly-guard`/`qa-scope-guard` cho Security, Lead, QA) để "ngoài scope bị cấm" thật sự được thực thi. | Chỉ siết thêm, không mở thêm quyền. |
| 5 | Mọi role đều được ghi `QUESTIONS.md` và `TASKS.md`, dù scope ghi của role không có hai file này. | Có: nếu không agent không có cách báo câu hỏi cho leader. | Ngoại lệ cố định trong `guardlib.ALWAYS_WRITABLE`. |
| 6 | Thành viên bị cấm `git push` tới nhánh khác `agent/*`, nhưng chế độ tương tác (người ngồi máy) có bị ép không? | Ở chế độ tương tác chỉ cấm push lên nhánh bảo vệ (main, master, release*, develop) và cấm force; ép `agent/*` chỉ khi chạy `cc-auto`. | Muốn ép cả chế độ tương tác thì đổi `_push_problem`. |
| 7 | Danh sách nhánh chính: main, release. | Thêm master và develop; chỉnh được trong `.claude/crew.json` (`protected_branches`). | |
| 8 | Ngưỡng "bị chặn liên tiếp nhiều lần thì dừng hẳn". | 5 lần liên tiếp (chỉ ở chế độ tự động), chỉnh bằng `max_consecutive_blocks` hoặc `GUARDRAILS_MAX_BLOCKS`. Bất kỳ lần cho qua nào đặt lại bộ đếm. | |
| 9 | Ngưỡng "chi phí vượt mức" và "nhiều commit liền bị cổng chặn" chưa có số. | Chi phí: chưa làm (cần số liệu từ gói/API, hook không thấy). Commit bị chặn được tính chung vào bộ đếm chặn liên tiếp. | Cần quyết nếu muốn trần chi phí riêng. |
| 10 | Chặn đọc file nhạy cảm bằng lệnh Bash chỉ là heuristic (không chặn được mọi cách, ví dụ ghép chuỗi tên file trong mã). | Chặn các cách phổ biến (`cat`, `source`, chuyển hướng, glob, `$(...)`, `bash -c`, `python -c`). Lớp thật sự là: giữ secret staging/prod ngoài workspace, `.env` dev chỉ có giá trị dev, sandbox bắt buộc. | Không dựa riêng vào hook. |
| 11 | Tên khoá cấu hình Claude Code (`sandbox.failIfUnavailable`, `permissions.disableBypassPermissionsMode`, `extraKnownMarketplaces.*.ref`, sự kiện `ConfigChange`, cờ `--worktree`, `--permission-mode auto`) tuỳ phiên bản. | Dùng theo tài liệu hiện biết; `doctor` kiểm bản Claude Code nhưng chưa kiểm từng khoá. | Chạy thử trên một máy agent thật trước khi triển khai rộng. |
| 12 | Skill cộng đồng cho nhóm có code | Đã chép (xem `vendor/community/*/PROVENANCE.md`): `frontend-design`, `web-design-guidelines`, `react-best-practices`, `composition-patterns`, `react-native-skills`, `webapp-testing`, `mcp-builder`, Trail of Bits (`differential-review`, `sharp-edges`, `codeql`, `semgrep`, `sarif-parsing`). **Không chép script, workflow, ảnh** vì chưa ai review mã; skill nào tham chiếu script (`webapp-testing`, `codeql`, `semgrep`, `docx`, `mcp-builder`) chạy ở chế độ chỉ đọc hướng dẫn. | Quyết định có review và nạp thêm script không; Trail of Bits dùng CC-BY-SA-4.0 (ShareAlike), cần pháp chế xem có ràng buộc gì khi dùng nội bộ. |
| 12b | `next-best-practices` có trong kế hoạch | **Chưa nạp**: kho `vercel-labs/next-skills` đã chuyển sang `vercel/next.js` (`skills/`) và phần kiến thức tham chiếu nay đi kèm tài liệu của Next.js, không còn là skill. | Chọn: dùng skill workflow của `vercel/next.js`, hay bỏ mục này khỏi kế hoạch. |
| 13 | MCP của 8 role kỹ thuật (`plugins/role-*/.mcp.json`): GitHub (chỉ đọc), PostgreSQL chỉ đọc, Playwright, Figma, Context7. | Đã cấu hình, khoá phiên bản; không có secret, token lấy từ biến môi trường `GITHUB_MCP_TOKEN` và `DEV_DB_READONLY_URL` (tài khoản bot/chỉ đọc do leader cấp). Figma dùng đăng nhập OAuth của từng người. | Cloud provider (quyền đọc) cho DevOps và kho dữ liệu cho DBA: kế hoạch chưa nói hãng nào, chưa cấu hình. Cho biết hãng để thêm. |
| 14 | Skill ngữ cảnh công ty (`backend-conventions`, `api-style-guide`, `error-codes`, `company-design-system`, `frontend-conventions`, `mobile-release-process`, `test-strategy`, `test-data-rules`, `deploy-process`, `action-pinning-policy`, `security-policy`, `threat-model-template`, `metric-definitions`, `schema-guide`) | Đã tạo khung rỗng; chưa điền thì skill bảo Claude nói rõ là chưa có chuẩn và ghi câu hỏi. | Giao người giỏi nhất mỗi mảng viết và review. |
| 15 | Gitleaks quét diff khi commit. | Bắt buộc, không có đường thay thế: chưa cài gitleaks thì mọi commit bị chặn và `doctor` báo lỗi. Bộ quét tích hợp chạy thêm, không thay thế. | Cài gitleaks (cùng ruff, actionlint, zizmor) trên máy/image agent. |
| 16 | Pull Request do `setup project --open-pr` tạo cần tài khoản `gh` có quyền. | Chỉ chạy khi có cờ `--open-pr`; mặc định chỉ in thay đổi. | |
| 17 | `block-destructive-sql` chỉ xét lệnh gọi qua client SQL (psql, mysql, sqlite3, duckdb, bq...) và tool MCP có trường `query`/`sql`. | Không chặn migration (`alembic upgrade`) vì Backend được chạy migration lên phiên bản mới. | Quyền DB thật phải là tài khoản chỉ đọc ở phía server. |

Nguồn gốc: [leader-questions-code-roles.md](leader-questions-code-roles.md).
