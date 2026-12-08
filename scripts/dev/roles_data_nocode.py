"""Dữ liệu 6 role nhóm không viết code (BA, UX, Data analyst, Tech writer, PM, Support).

`build-roles.py` gộp file này vào ROLES của 8 role kỹ thuật. Scope chung của nhóm: đọc toàn bộ code (trừ phần
bị deny chung), chỉ ghi trong thư mục tài liệu của mình, không commit, không push. Bash chỉ được chạy lệnh xem
lịch sử git (allow_commands); lệnh khác bị từ chối và đi vào QUESTIONS.md, không dừng chờ người.
"""
from roles_data import NO_COMMIT, NO_PUSH, NO_PUBLISH

FILE_TOOLS = "Edit|Write|MultiEdit|NotebookEdit|Read|Glob|Grep|Bash"

HOOK_BINDINGS_NOCODE = {
    "docs-only-guard": ("PreToolUse", FILE_TOOLS, "shared"),
    "token-validate": ("PostToolUse", "Edit|Write|MultiEdit", "own"),
    "readonly-sql-guard": ("PreToolUse", "Bash|mcp__.*", "own"),
    "link-check": ("PostToolUse", "Edit|Write|MultiEdit", "own"),
    "pii-guard": ("PostToolUse", "Read|Grep|Glob|Bash|mcp__.*", "own"),
}

# Chỉ lệnh xem lịch sử git. Không cho thay thế lệnh/chuyển hướng ghi (guardlib chặn thêm).
GIT_HISTORY_ONLY = [
    r"^git\s+(log|show|diff|status|blame|shortlog|rev-parse|rev-list|ls-files|ls-tree|describe)(\s|$)",
    r"^git\s+tag\s+(-l|--list)(\s|$)",
    r"^git\s+branch(\s+(-a|-r|-v|-vv|--all|--remotes|--list|--show-current))*\s*$",
]
# Git có thể ghi file (--output), đọc ngoài repo (--no-index) hoặc đọc file nhạy cảm qua `git show REV:path`.
GIT_DENY = [
    r"--output|--no-index|--ext-diff|--open-files-in-pager",
    r"\.env(?![A-Za-z]|\.(example|sample|template|dist)\b)|\.(pem|key|p12|pfx|jks|keystore|tfstate|tfvars)\b"
    r"|id_(rsa|dsa|ecdsa|ed25519)|(^|[/\s:])(secrets?|\.ssh|\.aws|\.kube|\.gnupg)([/\s:]|$)|credentials",
]
BASE_DENY = [*GIT_DENY, NO_COMMIT, NO_PUSH, NO_PUBLISH]

CODE_EXT = [".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".sh", ".bash", ".zsh", ".rb", ".go", ".rs", ".java",
            ".kt", ".swift", ".c", ".cc", ".cpp", ".h", ".hpp", ".cs", ".php", ".sql", ".ps1"]
# Dữ liệu khách hàng thô / dữ liệu cá nhân chưa ẩn danh (quy ước thư mục; leader chỉnh trong scope.json nếu khác).
RAW_DATA = ["data/raw/**", "**/pii/**", "**/raw_pii/**", "**/exports/**", "**/*.csv", "**/*.sqlite", "**/*.sqlite3",
            "**/*.db", "**/dump*.sql"]
READ_ONLY_AGENT = "Read, Grep, Glob"

ROLES_NOCODE = {
    "ba": {
        "alias": "cc-ba",
        "description": "Vai trò BA / Product Owner: viết user story, đặc tả từ biên bản họp, phân tích tác động. Chỉ được sửa docs/specs/**.",
        "hooks": ["docs-only-guard"],
        "write": ["docs/specs/**"], "deny_write": [], "deny_ext": CODE_EXT,
        "allow_commands": GIT_HISTORY_ONLY, "deny_commands": BASE_DENY, "allow_bash": [],
        "skills": [
            ("write-user-story", "Viết user story kèm tiêu chí chấp nhận dạng Given/When/Then vào docs/specs/. Dùng khi có yêu cầu mới cần biến thành việc làm được.",
             ["Xác định người dùng, mục tiêu và giá trị; hỏi lại nếu một trong ba chưa rõ (ghi câu hỏi vào QUESTIONS.md, không đoán).",
              "Viết story dạng: Là <vai trò>, tôi muốn <việc>, để <lợi ích>.",
              "Viết tiêu chí chấp nhận dạng Given/When/Then: ít nhất một luồng chính, một trường hợp biên, một trường hợp lỗi.",
              "Ghi rõ ngoài phạm vi và phụ thuộc đã biết; mỗi story đủ nhỏ để hoàn thành trong một Pull Request.",
              "Lưu vào `docs/specs/<tên-tính-năng>/<tên-story>.md`; nếu cần tạo ticket Jira/Linear thì chỉ tạo qua MCP, không sửa ticket của người khác."]),
            ("spec-from-meeting", "Chuyển biên bản họp thành đặc tả: quyết định, yêu cầu, câu hỏi mở, việc phải làm. Dùng khi có biên bản hoặc ghi chú họp cần chốt thành tài liệu.",
             ["Đọc toàn bộ biên bản; tách riêng: quyết định đã chốt, yêu cầu, câu hỏi còn mở, việc có chủ.",
              "Chỉ ghi vào đặc tả những gì biên bản nói rõ; chỗ mơ hồ hoặc mâu thuẫn đưa vào mục câu hỏi mở, không tự điền.",
              "Mỗi yêu cầu có mã (R1, R2...) và trích dẫn nguồn (người nói, đoạn biên bản) để truy ngược.",
              "Lưu vào `docs/specs/<tên-tính-năng>/spec.md`, rồi nhờ subagent `requirement-checker` rà mâu thuẫn và thiếu sót."]),
            ("impact-analysis", "Đọc code để ước phạm vi ảnh hưởng của một thay đổi yêu cầu: module, API, dữ liệu, test bị chạm. Dùng trước khi ước lượng hoặc chốt thay đổi.",
             ["Tìm trong code các chỗ liên quan bằng Grep/Glob và `git log`; không sửa code.",
              "Liệt kê theo lớp: giao diện, API, dữ liệu/migration, tích hợp ngoài, test, tài liệu.",
              "Với mỗi chỗ ghi đường dẫn file, mức ảnh hưởng (thấp/vừa/cao) và độ chắc chắn (đã đọc code / suy đoán).",
              "Nêu rủi ro (thay đổi phá vỡ API, dữ liệu cũ) và câu hỏi cho tech lead; lưu vào `docs/specs/<tên>/impact.md`."]),
        ],
        "context_skills": ["story-template", "definition-of-done"],
        "agent": ("requirement-checker", "Rà yêu cầu chỉ đọc: tìm chỗ mâu thuẫn, thiếu, mơ hồ hoặc không kiểm thử được trong đặc tả và user story.",
                  READ_ONLY_AGENT,
                  "Bạn rà đặc tả và user story. Chỉ đọc, không sửa file. Tìm: mâu thuẫn giữa các yêu cầu, yêu cầu thiếu tiêu chí chấp nhận, thuật ngữ không nhất quán, phụ thuộc chưa nêu. Báo cáo theo mức độ, vị trí, vấn đề, câu hỏi cần BA trả lời."),
    },
    "ux": {
        "alias": "cc-ux",
        "description": "Vai trò UI/UX Designer: review thiết kế, đồng bộ token, viết ux-copy. Chỉ được sửa frontend/src/styles/** và design/**.",
        "hooks": ["readonly-guard", "token-validate"],
        "hook_matchers": {"readonly-guard": FILE_TOOLS},
        "write": ["frontend/src/styles/**", "design/**"], "deny_write": [],
        "allow_commands": GIT_HISTORY_ONLY, "deny_commands": BASE_DENY, "allow_bash": [],
        "skills": [
            ("design-review", "So màn hình đã dựng với design system và bản Figma, liệt kê chỗ lệch và lỗi accessibility. Dùng khi review một trang hoặc component trước khi chốt.",
             ["Lấy bản thiết kế qua Figma MCP (component, variable, layout) và đọc code của màn hình; xem trang thật qua trình duyệt khi có.",
              "So từng phần: màu, font, khoảng cách, component dùng đúng thư viện, trạng thái (hover, focus, lỗi, rỗng), responsive 375/768/1440.",
              "Kiểm tra accessibility: tương phản AA, thao tác bàn phím, nhãn aria.",
              "Báo cáo theo mức độ, vị trí, lệch gì so với thiết kế, đề xuất; việc sửa logic frontend ghi vào QUESTIONS.md cho role Frontend, không tự sửa."]),
            ("design-tokens-sync", "Đưa biến Figma thành token trong frontend/src/styles/ và giữ hai bên khớp. Dùng khi designer đổi màu, font, khoảng cách trên Figma.",
             ["Đọc variable từ Figma MCP và file token hiện có trong `frontend/src/styles/`.",
              "Lập bảng khác biệt: thêm, đổi giá trị, xoá; thay đổi xoá/đổi tên token đang dùng phải ghi vào QUESTIONS.md để leader duyệt.",
              "Sửa file token (JSON dạng $value/$type hoặc biến CSS); hook token-validate chạy sau mỗi lần lưu, còn lỗi thì sửa tiếp.",
              "Không sửa file ngoài thư mục style; ghi tóm tắt thay đổi token vào `design/tokens-changelog.md`."]),
            ("ux-copy", "Viết hoặc sửa nhãn nút, thông báo lỗi, chữ hướng dẫn theo giọng văn thương hiệu. Dùng khi cần chữ cho giao diện.",
             ["Đọc ngữ cảnh màn hình và giọng văn của công ty (skill `company-design-system` nếu đã có).",
              "Nhãn nút là động từ cụ thể; thông báo lỗi nói chuyện gì xảy ra, vì sao, người dùng làm gì tiếp; không đổ lỗi cho người dùng.",
              "Đưa 2 phương án ngắn cho mỗi chỗ, nêu phương án khuyến nghị; ghi độ dài tối đa nếu giao diện hạn chế.",
              "Lưu bảng chữ vào `design/copy/<màn-hình>.md`; không sửa chuỗi trong code, việc đó của role Frontend."]),
        ],
        "context_skills": ["company-design-system", "visual-qa"],
        "agent": ("ux-reviewer", "Review giao diện chỉ đọc: đọc code, đọc Figma, xem trang qua trình duyệt; báo chỗ lệch thiết kế và lỗi accessibility.",
                  "Read, Grep, Glob, mcp__figma, mcp__playwright",
                  "Bạn review giao diện. Chỉ đọc code, đọc Figma và xem trang qua trình duyệt; không sửa file. Báo cáo theo mức độ, vị trí, vấn đề, cách sửa."),
    },
    "da": {
        "alias": "cc-da",
        "description": "Vai trò Data analyst: phân tích SQL chỉ đọc, dựng dashboard, ghi định nghĩa chỉ số. Chỉ được sửa analytics/**.",
        "hooks": ["readonly-guard", "readonly-sql-guard"],
        "hook_matchers": {"readonly-guard": FILE_TOOLS},
        "write": ["analytics/**"], "deny_write": [],
        "deny_read": ["data/raw/**", "**/pii/**", "**/raw_pii/**"],
        "allow_commands": GIT_HISTORY_ONLY, "deny_commands": BASE_DENY, "allow_bash": [],
        "skills": [
            ("sql-analysis", "Trả lời câu hỏi dữ liệu bằng truy vấn SQL chỉ đọc trên kho dữ liệu, kèm giả định và giới hạn. Dùng khi cần số liệu hoặc điều tra một xu hướng.",
             ["Làm rõ câu hỏi, khoảng thời gian, định nghĩa chỉ số (đối chiếu `metric-definitions` nếu có); mơ hồ thì ghi QUESTIONS.md.",
              "Viết truy vấn đọc thuần qua MCP kho dữ liệu: một câu lệnh, luôn kết thúc bằng LIMIT; không đụng bảng dữ liệu cá nhân chưa ẩn danh.",
              "Kiểm tra kết quả: số dòng, null, trùng lặp, so với một nguồn khác nếu có.",
              "Lưu truy vấn và kết luận vào `analytics/<chủ-đề>/`, nêu rõ giả định và điều chưa chắc."]),
            ("build-dashboard", "Dựng dashboard HTML tự chứa (biểu đồ, bộ lọc, bảng) từ kết quả truy vấn đã chốt. Dùng khi cần chia sẻ số liệu cho người khác xem.",
             ["Chỉ dùng dữ liệu đã được truy vấn và kiểm tra; không hardcode số bịa.",
              "Mỗi biểu đồ có tiêu đề nói điều nó cho thấy, đơn vị, khoảng thời gian; chọn loại biểu đồ hợp kiểu dữ liệu.",
              "Dữ liệu nhúng chỉ gồm số đã tổng hợp, không có dòng cá nhân.",
              "Lưu vào `analytics/dashboards/<tên>.html`, rồi nhờ subagent `metric-checker` kiểm lại số."]),
            ("metric-definition", "Ghi định nghĩa chỉ số thống nhất: công thức, nguồn, bộ lọc, đơn vị, chủ sở hữu. Dùng khi có chỉ số mới hoặc hai nơi tính khác nhau.",
             ["Mô tả chỉ số bằng lời, rồi công thức chính xác (tử số, mẫu số, bộ lọc, múi giờ, cách xử lý null).",
              "Chỉ rõ bảng/cột nguồn và một truy vấn mẫu (có LIMIT).",
              "Ghi các định nghĩa trùng hoặc mâu thuẫn đang dùng và đề xuất bản thống nhất; quyết định cuối thuộc leader.",
              "Lưu vào `analytics/metrics/<tên-chỉ-số>.md`."]),
        ],
        "context_skills": ["metric-definitions", "schema-guide"],
        "agent": ("metric-checker", "Kiểm lại số liệu trước khi gửi, quyền chỉ đọc: chạy lại truy vấn, đối chiếu định nghĩa chỉ số, tìm lỗi tổng hợp.",
                  "Read, Grep, Glob, mcp__warehouse",
                  "Bạn kiểm số liệu. Chỉ đọc file và truy vấn kho dữ liệu bằng tài khoản chỉ đọc; không sửa file. Chạy lại truy vấn, so với định nghĩa chỉ số, tìm trùng lặp, lệch múi giờ, lọc sai. Báo cáo theo mức độ, vị trí, vấn đề, số đúng nếu tính được."),
    },
    "doc": {
        "alias": "cc-doc",
        "description": "Vai trò Tech writer: tài liệu API, hướng dẫn người dùng, changelog. Chỉ được sửa docs/** và README*; không ghi file code.",
        "hooks": ["docs-only-guard", "link-check"],
        "write": ["docs/**", "README*"], "deny_write": [], "deny_ext": CODE_EXT,
        "allow_commands": GIT_HISTORY_ONLY, "deny_commands": BASE_DENY, "allow_bash": [],
        "skills": [
            ("api-docs", "Viết tài liệu API từ đặc tả (OpenAPI) và code hiện tại: mô tả, tham số, ví dụ, mã lỗi. Dùng khi API mới hoặc đổi.",
             ["Đọc đặc tả API và code route liên quan (chỉ đọc); chỗ đặc tả và code lệch nhau thì ghi vào QUESTIONS.md, không tự chọn bên.",
              "Với mỗi endpoint: mục đích, phương thức và đường dẫn, tham số, ví dụ yêu cầu/phản hồi, mã lỗi.",
              "Ví dụ chỉ dùng dữ liệu giả; không chép giá trị thật từ log hay cấu hình.",
              "Lưu vào `docs/api/`; hook link-check chạy sau mỗi lần lưu, còn link hỏng thì sửa."]),
            ("user-guide", "Viết hướng dẫn người dùng theo tác vụ: mục tiêu, các bước, kết quả mong đợi, lỗi thường gặp. Dùng khi có tính năng mới cần hướng dẫn.",
             ["Xác định người đọc và việc họ muốn làm; đọc đặc tả và thử luồng qua code/tài liệu có sẵn.",
              "Mỗi tác vụ một trang: điều kiện cần, các bước đánh số (một hành động mỗi bước), kết quả mong đợi, xử lý lỗi thường gặp.",
              "Dùng thuật ngữ nhất quán với `docs/glossary.md` nếu có.",
              "Lưu vào `docs/guides/`; không ghi file code; nhờ subagent `docs-reviewer` so với code hiện tại."]),
            ("changelog", "Soạn changelog hướng người dùng từ các thay đổi đã merge. Dùng khi chuẩn bị phát hành hoặc cuối sprint.",
             ["Đọc lịch sử git từ lần phát hành trước (`git log`).",
              "Nhóm thành: tính năng mới, cải tiến, sửa lỗi, thay đổi phá vỡ; viết cho người dùng cuối, không dùng tên commit thô.",
              "Thay đổi phá vỡ nêu rõ cách chuyển đổi.",
              "Lưu vào `docs/changelog.md`; `CHANGELOG.md` ở gốc repo thuộc tech lead, không sửa."]),
        ],
        "context_skills": ["docs-style-guide", "glossary"],
        "agent": ("docs-reviewer", "So tài liệu với code hiện tại, chỉ đọc: tìm chỗ tài liệu sai, cũ, thiếu hoặc ví dụ không chạy được.",
                  READ_ONLY_AGENT,
                  "Bạn so tài liệu với code. Chỉ đọc, không sửa file. Với mỗi khẳng định kỹ thuật trong tài liệu, tìm bằng chứng trong code; báo cáo theo mức độ, vị trí trong tài liệu, vấn đề, nội dung đúng theo code."),
    },
    "pm": {
        "alias": "cc-pm",
        "description": "Vai trò PM / Scrum master: báo cáo sprint, tóm tắt standup, nhật ký rủi ro. Chỉ được sửa docs/reports/**.",
        "hooks": ["readonly-guard"],
        "hook_matchers": {"readonly-guard": FILE_TOOLS},
        "write": ["docs/reports/**"], "deny_write": [],
        "allow_commands": GIT_HISTORY_ONLY, "deny_commands": BASE_DENY, "allow_bash": [],
        "skills": [
            ("sprint-report", "Soạn báo cáo sprint từ ticket Jira/Linear và lịch sử git: đã xong, dở dang, trễ, rủi ro. Dùng cuối sprint hoặc khi cần báo cáo tiến độ.",
             ["Đọc ticket của sprint qua MCP Jira/Linear (chỉ đọc) và `git log` cùng khoảng thời gian.",
              "Số liệu (tổng, xong, dở, trễ) phải đếm từ ticket thật; ghi rõ nguồn và thời điểm lấy.",
              "Với việc trễ hoặc kẹt nêu nguyên nhân có bằng chứng; không đoán nguyên nhân.",
              "Lưu vào `docs/reports/sprint-<số>.md`, rồi nhờ subagent `report-checker` đối chiếu số liệu với ticket."]),
            ("standup-summary", "Tóm tắt standup hằng ngày từ ticket và commit: hôm qua, hôm nay, vướng mắc. Dùng mỗi sáng hoặc khi cần tóm tắt nhanh.",
             ["Lấy thay đổi ticket và commit trong 24 giờ qua; không bịa việc không có trong nguồn.",
              "Chia theo người: đã làm, sẽ làm, vướng mắc (chỉ những gì có dấu vết trong ticket/commit).",
              "Việc có vẻ đứng yên quá 2 ngày hoặc phụ thuộc chưa xong thì đánh dấu để hỏi lại, không kết luận.",
              "Lưu vào `docs/reports/standup/<ngày>.md`."]),
            ("risk-log", "Cập nhật nhật ký rủi ro: mô tả, khả năng, tác động, người phụ trách, hạn xử lý. Dùng khi có rủi ro mới hoặc rà rủi ro định kỳ.",
             ["Đọc nhật ký hiện tại `docs/reports/risk-log.md` và ticket/commit mới để phát hiện rủi ro mới hoặc đã đổi.",
              "Mỗi rủi ro: mô tả, khả năng, tác động, người phụ trách, hạn, trạng thái; rủi ro đã đóng thì giữ lại và ghi ngày đóng.",
              "Rủi ro cần quyết định của leader thì ghi thêm vào QUESTIONS.md.",
              "Chỉ sửa file nhật ký rủi ro, không sửa ticket."]),
        ],
        "context_skills": ["definition-of-done"],
        "agent": ("report-checker", "Đối chiếu số liệu trong báo cáo với ticket Jira/Linear, chỉ đọc: tìm số sai, thiếu nguồn, kết luận không có bằng chứng.",
                  "Read, Grep, Glob, mcp__jira, mcp__linear",
                  "Bạn kiểm báo cáo. Chỉ đọc báo cáo và ticket; không sửa file hay ticket. Đếm lại từng con số từ ticket, kiểm kết luận có bằng chứng. Báo cáo theo mức độ, vị trí, vấn đề, số đúng."),
    },
    "cs": {
        "alias": "cc-cs",
        "description": "Vai trò Support / CS: phân loại ticket, tra lỗi đã biết, soạn câu trả lời. Không ghi repo; dữ liệu cá nhân bị che.",
        "hooks": ["readonly-guard", "pii-guard"],
        "hook_matchers": {"readonly-guard": FILE_TOOLS},
        "write": [], "deny_write": [], "deny_read": RAW_DATA,
        "allow_commands": GIT_HISTORY_ONLY, "deny_commands": BASE_DENY, "allow_bash": [],
        "skills": [
            ("triage-ticket", "Phân loại ticket hỗ trợ: loại vấn đề, mức độ, team phụ trách, thông tin còn thiếu. Dùng khi có ticket mới hoặc hàng chờ cần xử lý.",
             ["Đọc ticket qua MCP helpdesk; dữ liệu cá nhân đã bị che, không cố khôi phục.",
              "Phân loại: lỗi / câu hỏi / yêu cầu tính năng / sự cố bảo mật; mức độ theo ảnh hưởng (số người, mất dữ liệu, có cách tránh không).",
              "Dùng `known-issues-lookup` để xem đã có lỗi trùng chưa; chuyển đúng team kèm tóm tắt và bước tái hiện.",
              "Nghi ngờ lộ dữ liệu hoặc bảo mật thì mức cao nhất và ghi QUESTIONS.md cho leader ngay."]),
            ("known-issues-lookup", "Tra lỗi đã biết và cách khắc phục từ tài liệu, lịch sử git và ticket. Dùng khi cần biết một triệu chứng đã có lời giải chưa.",
             ["Tìm theo triệu chứng, thông báo lỗi, tên tính năng trong `docs/` và ticket đã đóng.",
              "Dùng `git log` để biết lỗi đã sửa ở phiên bản nào.",
              "Trả về: lỗi trùng (kèm link ticket), trạng thái, cách tạm thời, phiên bản sửa; không có thì nói rõ là chưa thấy, đừng bịa.",
              "Không ghi vào repo; kết quả trả lời trực tiếp."]),
            ("reply-draft", "Soạn bản nháp trả lời khách hàng, người gửi duyệt rồi mới gửi. Dùng khi đã triage xong và cần câu trả lời.",
             ["Đọc ticket đã che dữ liệu cá nhân và kết quả tra lỗi đã biết.",
              "Viết ngắn, đúng giọng thương hiệu: ghi nhận vấn đề, giải pháp hoặc bước tiếp theo, mốc thời gian chỉ khi có căn cứ.",
              "Không hứa điều chưa được team xác nhận; không dán dữ liệu cá nhân hay nội dung kỹ thuật nội bộ.",
              "Trả bản nháp trong cuộc trò chuyện để người gửi sửa và gửi; không tự gửi."]),
        ],
        "context_skills": [],
        "agent": ("triage-agent", "Đọc tài liệu và hệ thống helpdesk để phân loại ticket, chỉ đọc; dữ liệu cá nhân đã bị che.",
                  "Read, Grep, Glob, mcp__helpdesk",
                  "Bạn phân loại ticket hỗ trợ. Chỉ đọc tài liệu và helpdesk; không sửa file hay ticket. Trả về loại, mức độ, team phụ trách, thông tin còn thiếu, lỗi đã biết trùng (nếu có)."),
    },
}

CONTEXT_SKILL_DESC_NOCODE = {
    "visual-qa": "Quy trình kiểm giao diện của công ty: chụp màn hình 375/768/1440 px, so với Figma, liệt kê chỗ lệch. Nạp khi review giao diện đã dựng.",
    "story-template": "Mẫu user story và tiêu chí chấp nhận của công ty. Nạp khi viết story hoặc đặc tả.",
    "definition-of-done": "Định nghĩa 'xong' của công ty cho story, task và sprint. Nạp khi viết tiêu chí chấp nhận hoặc báo cáo tiến độ.",
    "docs-style-guide": "Hướng dẫn văn phong và định dạng tài liệu của công ty. Nạp khi viết hoặc sửa tài liệu.",
    "glossary": "Bảng thuật ngữ thống nhất của công ty. Nạp khi viết tài liệu, đặc tả hoặc ux-copy.",
}


# MCP cho role không code: dùng lại định nghĩa server của roles_data (khoá phiên bản, token lấy từ biến môi trường).
# Chưa có Jira/Linear/Confluence/Notion, kho dữ liệu, helpdesk: tên và endpoint thật do công ty quyết (xem docs/QUESTIONS-FOR-LEADER.md).
ROLE_MCP_NOCODE = {
    "ux": ["figma", "playwright"],
    "doc": ["github"],
}
