"""Nội dung chi tiết cho skill tự viết: devops, security, dba, lead."""

EXTRAS = {
    "bump-action": {
        "inputs": [
            "Tên action cần nâng hoặc thêm (owner/repo) và file workflow đang dùng nó trong `.github/`.",
            "Tag/phiên bản đích (vd v4.2.0); nếu chưa rõ, tra release mới nhất bằng `gh api repos/<owner>/<repo>/releases/latest` (chỉ đọc).",
            "Nội dung skill `action-pinning-policy` (nếu đã điền).",
        ],
        "template": """## Nâng action: <owner/repo>

- Workflow bị ảnh hưởng: <đường dẫn .github/workflows/...>
- Phiên bản cũ -> mới: <vX.Y.Z> -> <vA.B.C>
- Commit SHA đầy đủ (40 ký tự): <sha>
- Cách tra SHA: <lệnh đã dùng, vd git ls-remote https://github.com/<owner>/<repo> refs/tags/<tag>*>

### Dòng đã đổi
~~~yaml
- uses: <owner/repo>@<sha-40-ky-tu> # <vA.B.C>
~~~

### Thay đổi phá vỡ trong release notes
- <không có | mô tả + chỗ phải sửa>

### Kết quả kiểm
- actionlint: <đạt | lỗi ...>
- zizmor: <đạt | cảnh báo ...>

### Cần leader làm
- Chạy thử workflow trên nhánh và bấm merge (role này không tự chạy workflow).
""",
        "checklist": [
            "Mọi dòng `uses:` vừa sửa có dạng `owner/repo@<40 ký tự hex>`, không phải tag hay nhánh.",
            "SHA lấy từ chính repo gốc của action (không từ fork), và là SHA của commit, không phải SHA của tag annotated.",
            "Mỗi dòng có comment `# vX.Y.Z` đúng với SHA.",
            "Đã đọc release notes giữa phiên bản cũ và mới, ghi rõ có/không thay đổi phá vỡ.",
            "actionlint và zizmor đã chạy, kết quả ghi trong báo cáo.",
            "Chỉ sửa trong `.github/**`; không chạy workflow, không commit/push.",
        ],
        "example": """**Đúng**
~~~yaml
- uses: example-org/example-action@0000000000000000000000000000000000000000 # v4.2.0
~~~
SHA đủ 40 ký tự, có comment version, kèm ghi chú đã đọc release notes v4.1 -> v4.2.

**Sai**
~~~yaml
- uses: example-org/example-action@v4
~~~
Tag có thể bị đẩy sang commit khác; `require-sha-pin` sẽ chặn. SHA rút gọn 7 ký tự cũng sai vì có thể trùng.
""",
        "pitfalls": [
            "Lấy SHA của tag annotated (object tag) thay vì commit: dùng `refs/tags/<tag>^{}` hoặc `gh api repos/<o>/<r>/commits/<tag> --jq .sha`.",
            "Quên cập nhật comment version nên SHA và comment lệch nhau; luôn sửa cả hai cùng lúc.",
            "Bỏ qua release notes: đọc mục breaking change và input bị đổi tên trước khi coi là xong.",
            "Cố chạy workflow để thử: không làm; đề xuất leader chạy.",
            "Chuẩn ghim của công ty chưa có: ghi rõ chưa có chuẩn và thêm câu hỏi vào QUESTIONS.md theo skill `action-pinning-policy` nếu đã điền.",
        ],
    },
    "dockerfile-review": {
        "inputs": [
            "Đường dẫn Dockerfile cần rà (và `.dockerignore` cạnh nó).",
            "Mục đích image (chạy dịch vụ, job, công cụ build) và nền tảng đích.",
            "Chuẩn base image/registry của công ty: theo skill `deploy-process` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Rà Dockerfile: <đường dẫn>

- Hadolint: <số lỗi/cảnh báo | không có hadolint>
- Build thử: <thành công | lỗi ...>
- Trivy image: <số lỗ hổng CRITICAL/HIGH | không có trivy>

| Mức | Vị trí (dòng) | Vấn đề | Cách sửa |
|---|---|---|---|
| <Cao/Trung bình/Thấp> | <Dockerfile:N> | <mô tả> | <đề xuất> |

### Kiểm nhanh
- Base image cố định tag/digest: <có | không>
- `USER` không phải root: <có | không>
- Không COPY file nhạy cảm (.env, khoá): <đạt | vi phạm>
- Thứ tự layer tận dụng cache: <đạt | cần đổi>
- Secret không nằm trong ARG/ENV/layer: <đạt | vi phạm>

### Đã sửa
- <thay đổi trong Dockerfile*>
""",
        "checklist": [
            "Dòng `FROM` không dùng `latest` hoặc không tag; có tag cố định hoặc digest.",
            "Có `USER` chạy ứng dụng bằng tài khoản không phải root.",
            "Không có `COPY . .` kéo theo `.env`, khoá, `.git`; `.dockerignore` loại chúng.",
            "Không có secret trong `ARG`, `ENV` hay `RUN` (kể cả giá trị mẫu trông như thật).",
            "Lệnh cài phụ thuộc đặt trước `COPY` mã nguồn để tận dụng cache; gộp `RUN` dọn cache cùng lớp.",
            "Đã chạy hadolint và build thử (hoặc ghi rõ công cụ nào thiếu).",
            "Chỉ sửa trong `**/Dockerfile*`; phần ngoài scope ghi vào QUESTIONS.md.",
        ],
        "example": """**Đúng**
~~~dockerfile
FROM example.com/base/python:3.12-slim@sha256:0000000000000000000000000000000000000000000000000000000000000000
RUN useradd --system app
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/
USER app
~~~

**Sai**
~~~dockerfile
FROM python:latest
ENV API_TOKEN=<REDACTED>
COPY . .
~~~
Base `latest` không tái lập được, token nằm lại trong layer, `COPY . .` có thể kéo `.env`, chạy bằng root.
""",
        "pitfalls": [
            "Xoá secret ở layer sau tưởng là sạch: layer trước vẫn chứa; dùng build secret mount hoặc không đưa vào image.",
            "Chỉ nhìn hadolint: vẫn phải đọc tay phần COPY và ENV.",
            "Ghim digest nhưng không ghi version bên cạnh: thêm tag trước digest để người đọc biết bản nào.",
            "Đổi USER làm hỏng quyền ghi thư mục: build thử và kiểm tra thư mục cần ghi có chown đúng.",
        ],
    },
    "incident-runbook": {
        "inputs": [
            "Mô tả sự cố: triệu chứng, thời điểm bắt đầu (kèm múi giờ), hệ thống/dịch vụ bị ảnh hưởng.",
            "Nguồn log và sự kiện được đọc: file log, `kubectl get/describe`, `git log` các thay đổi gần đây.",
            "Quy trình ứng cứu/escalation của công ty: theo skill `deploy-process` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Sự cố: <tên ngắn>

- Mức độ: <ước lượng + căn cứ>
- Phát hiện lúc: <thời điểm> | Ảnh hưởng: <ai/chức năng nào, từ khi nào>

### Timeline
| Giờ | Sự kiện | Nguồn |
|---|---|---|
| <hh:mm> | <dấu hiệu đầu tiên> | <log/lệnh> |
| <hh:mm> | <thay đổi gần nhất: deploy/config> | <git log/...> |

### Giả thuyết nguyên nhân
1. <giả thuyết> - bằng chứng: <...> - độ chắc: <cao/vừa/thấp>

### Đề xuất khắc phục (leader thực hiện)
1. <bước> - lệnh/thao tác: <...> - tác động: <...>

### Rollback
- <cách quay lại bản trước, điều kiện kích hoạt>

### Việc còn chưa rõ
- <câu hỏi, đã ghi QUESTIONS.md>
""",
        "checklist": [
            "Mọi lệnh đã chạy đều chỉ đọc (get, describe, logs, git log); không có apply/delete/restart.",
            "Timeline sắp theo thời gian, mỗi dòng có nguồn kiểm chứng được.",
            "Có mục thay đổi gần nhất trước giờ xảy ra sự cố (deploy, config, phụ thuộc).",
            "Giả thuyết tách khỏi sự thật đã quan sát; mỗi giả thuyết có bằng chứng và độ chắc.",
            "Có bước khắc phục và rollback, ghi rõ do leader thực hiện.",
            "Log trích vào báo cáo đã che token, mật khẩu, dữ liệu cá nhân (<REDACTED>).",
        ],
        "example": """**Đúng**
~~~
| 09:12 | Tỉ lệ 5xx của api.example.com tăng từ 0% lên 18% | kubectl logs (đọc) |
| 09:05 | Deploy bản 1.8.0 hoàn tất | git log main |
Giả thuyết 1: bản 1.8.0 đổi cấu hình pool DB - độ chắc: vừa.
Đề xuất (leader làm): rollback về 1.7.3.
~~~

**Sai**
~~~
Đã chạy kubectl rollout restart để thử lại, hết lỗi.
~~~
Thao tác thay đổi trên prod thuộc về leader; hơn nữa mất bằng chứng và không rõ nguyên nhân.
""",
        "pitfalls": [
            "Kết luận nguyên nhân quá sớm: ghi là giả thuyết cho tới khi có bằng chứng trực tiếp.",
            "Quên múi giờ khi ghép log của nhiều nguồn: quy về một múi giờ và ghi rõ.",
            "Dán log nguyên văn có token hoặc email người dùng: che trước khi đưa vào báo cáo.",
            "Tự khắc phục trên prod: chỉ đề xuất, ghi vào QUESTIONS.md cho leader.",
        ],
    },
    "threat-model": {
        "inputs": [
            "Mô tả tính năng/kiến trúc cần phân tích và tài liệu thiết kế liên quan.",
            "Danh sách thành phần, kho dữ liệu, dịch vụ ngoài, người dùng/vai trò.",
            "Skill `threat-model-template` và `security-policy` (mức độ, phân loại dữ liệu): theo đó nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Threat model: <tính năng/hệ thống>

### Phạm vi và tài sản
- Trong phạm vi: <...> | Ngoài phạm vi: <...>
- Tài sản cần bảo vệ: <dữ liệu, tài khoản, khả năng dịch vụ>

### Ranh giới tin cậy và luồng dữ liệu
- <Thành phần A> -> <Thành phần B>: <dữ liệu gì>, qua <giao thức>, ranh giới: <...>

### Mối đe doạ theo STRIDE
| Thành phần | Loại (S/T/R/I/D/E) | Mối đe doạ | Mức | Biện pháp hiện có | Khoảng trống |
|---|---|---|---|---|---|
| <...> | <...> | <...> | <Cao/TB/Thấp> | <...> | <...> |

### Khuyến nghị (ưu tiên)
1. <việc> - người nên nhận: <vai trò> - giảm mối đe doạ: <#>

### Giả định và câu hỏi mở
- <...>
""",
        "checklist": [
            "Có ranh giới tin cậy và luồng dữ liệu, mỗi luồng nêu dữ liệu và giao thức.",
            "Mọi thành phần trong phạm vi đều được xét đủ 6 loại STRIDE (loại nào không áp dụng ghi rõ lý do).",
            "Mỗi mối đe doạ có mức độ, biện pháp hiện có và khoảng trống cụ thể.",
            "Mức độ dùng thang của `security-policy` nếu có; nếu chưa, ghi rõ đang dùng thang tạm.",
            "Khuyến nghị xếp theo ưu tiên và gắn với mối đe doạ cụ thể.",
            "Báo cáo ghi trong `reports/security/`; không sửa code, không commit.",
        ],
        "example": """**Đúng**
~~~
| API tải tệp | I | Tệp của người dùng A đọc được bằng URL đoán được | Cao | Không có | Thiếu kiểm quyền theo chủ tệp |
~~~
Cụ thể, có khoảng trống kiểm chứng được và hướng sửa.

**Sai**
~~~
Hệ thống có thể bị tấn công. Nên tăng cường bảo mật.
~~~
Không nêu thành phần, loại đe doạ, mức độ hay biện pháp; không hành động được.
""",
        "pitfalls": [
            "Liệt kê mối đe doạ chung chung không gắn với thành phần: mỗi dòng phải nêu thành phần cụ thể.",
            "Bỏ qua dịch vụ ngoài và tài khoản dịch vụ: vẽ cả chúng vào luồng dữ liệu.",
            "Tự bịa thang mức độ: dùng thang công ty hoặc nói rõ là tạm.",
            "Đưa giá trị secret thật vào báo cáo làm ví dụ: chỉ nêu tên và vị trí.",
        ],
    },
    "audit-deps": {
        "inputs": [
            "Các tệp khoá phụ thuộc: requirements*.txt, package-lock.json, v.v.; và image container cần quét.",
            "Công cụ khả dụng: `pip-audit`, `npm audit`, `trivy` (ghi rõ cái nào thiếu).",
            "Ngưỡng mức độ và thời hạn xử lý: theo skill `security-policy` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Rà phụ thuộc: <dự án> - <ngày>

- Phạm vi quét: <Python | Node | image ...> | Công cụ: <tên + phiên bản>
- Không quét được: <hệ sinh thái/công cụ thiếu>

| Mức | Thư viện | Bản đang dùng | Bản sửa | Mã lỗ hổng (CVE/GHSA) | Khai thác được trong code? |
|---|---|---|---|---|---|
| <Cao/TB/Thấp> | <tên> | <ver> | <ver> | <ID> | <có/không/chưa rõ + căn cứ> |

### Tóm tắt
- Cao: <n> | Trung bình: <n> | Thấp: <n>

### Đề xuất (người sửa là dev/leader, không tự nâng bản)
1. <thư viện> -> <ver>: <ghi chú tương thích>
""",
        "checklist": [
            "Ghi rõ phạm vi đã quét và phạm vi không quét được.",
            "Mỗi lỗ hổng có mã (CVE/GHSA), bản đang dùng và bản sửa.",
            "Kết quả gom theo mức độ rồi theo thư viện, không trùng dòng.",
            "Cột 'khai thác được' có căn cứ (đã tìm chỗ gọi trong code) hoặc ghi 'chưa rõ'.",
            "Không chạy lệnh nâng bản hay sửa tệp khoá; chỉ lệnh quét chế độ đọc.",
            "Báo cáo ghi trong `reports/security/`.",
        ],
        "example": """**Đúng**
~~~
| Cao | example-lib | 1.2.0 | 1.2.5 | CVE-0000-00000 | Có: src/upload.py gọi parse() với dữ liệu người dùng |
~~~

**Sai**
~~~
Đã chạy npm audit fix, mọi lỗ hổng đã được vá.
~~~
Tự nâng phiên bản vượt vai trò (chỉ báo cáo) và có thể phá vỡ tương thích.
""",
        "pitfalls": [
            "Chạy `npm audit fix`: là lệnh sửa; chỉ dùng `npm audit` để đọc.",
            "Coi mọi CVE đều nghiêm trọng như nhau: xét xem mã dự án có gọi đường dễ tổn thương không.",
            "Chỉ quét phụ thuộc trực tiếp: kết quả công cụ đã gồm phụ thuộc gián tiếp, đừng lọc bỏ.",
            "Im lặng khi thiếu công cụ: ghi rõ phạm vi chưa quét.",
        ],
    },
    "secret-sweep": {
        "inputs": [
            "Kho cần quét và phạm vi (toàn bộ lịch sử, hay nhánh cụ thể).",
            "Có `gitleaks` hay không; tệp cấu hình/allowlist của dự án nếu có.",
            "Quy trình xoay vòng secret của công ty: theo skill `security-policy` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Quét secret: <kho> - <ngày>

- Lệnh: `gitleaks git --redact` | Phạm vi: <toàn bộ lịch sử | ...>
- Tổng phát hiện: <n> (thật: <n>, nghi dương tính giả: <n>)

| Loại secret | File | Dòng | Commit (rút gọn) | Còn trong HEAD? | Đánh giá |
|---|---|---|---|---|---|
| <vd khoá cloud, token API> | <đường dẫn> | <n> | <sha7> | <có/không> | <thật/nghi giả + lý do> |

Giá trị secret: KHÔNG ghi trong báo cáo này (<REDACTED>).

### Đề xuất cho leader
1. Xoay vòng (thu hồi và cấp mới) secret: <loại, nơi cấp>
2. Dọn khỏi lịch sử (nếu leader quyết định): <ghi chú>
3. Chặn tái phát: <pre-commit/secret-scan>
""",
        "checklist": [
            "Lệnh quét có `--redact`; báo cáo không chứa giá trị secret, kể cả một phần.",
            "Mỗi phát hiện nêu loại, file, dòng, commit; không nêu nội dung.",
            "Có phân loại thật hay nghi dương tính giả kèm lý do.",
            "Mỗi secret thật có đề xuất xoay vòng, người thực hiện là leader/chủ hệ thống.",
            "Đã nêu rõ secret còn trong HEAD hay chỉ nằm trong lịch sử.",
            "Báo cáo chỉ ghi trong `reports/security/`; không mở tệp `.env`/khoá để đối chiếu.",
        ],
        "example": """**Đúng**
~~~
| Khoá truy cập cloud | config/deploy.yaml | 14 | 1a2b3c4 | Không (đã xoá ở commit sau) | Thật; giá trị: <REDACTED>; cần xoay vòng |
~~~

**Sai**
~~~
Tìm thấy khoá AWS: <chuỗi khoá đầy đủ>, ở file config/deploy.yaml.
~~~
In giá trị secret vào báo cáo làm nó lộ thêm một chỗ nữa.
""",
        "pitfalls": [
            "Quên `--redact` rồi dán kết quả vào báo cáo: luôn bật cờ này.",
            "Cho rằng xoá khỏi HEAD là xong: secret trong lịch sử vẫn dùng được cho tới khi xoay vòng.",
            "Bỏ qua dương tính giả mà không ghi lý do: ghi để lần sau không phải rà lại.",
            "Tự mở tệp nhạy cảm để kiểm giá trị còn hiệu lực: không làm; để leader kiểm.",
        ],
    },
    "query-review": {
        "inputs": [
            "Câu truy vấn cần rà và nơi nó chạy (tệp code, báo cáo, migration).",
            "Kết nối DB dev bằng tài khoản chỉ đọc; không dùng prod.",
            "Kích thước bảng liên quan (ước lượng) và triệu chứng (chậm bao lâu, tần suất).",
            "Schema: theo skill `schema-guide` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Rà truy vấn: <tên/vị trí>

~~~sql
<câu truy vấn>
~~~

- Môi trường: <DB dev, tài khoản chỉ đọc> | Kích thước bảng: <ước lượng>
- Lệnh: `EXPLAIN` <không ANALYZE vì bảng lớn | ANALYZE trên bảng nhỏ>

### Quan sát từ kế hoạch
| Nút kế hoạch | Vấn đề | Ảnh hưởng |
|---|---|---|
| <Seq Scan trên ...> | <quét toàn bảng/sắp xếp lớn/join thiếu index> | <...> |

### Đề xuất
1. Viết lại: <truy vấn mới>
2. Index (nếu cần): <cột, thứ tự> - chi phí: <ghi chậm hơn, dung lượng>

### Chưa kiểm chứng được
- <điều gì cần chạy thật trên dữ liệu đủ lớn>
""",
        "checklist": [
            "Chỉ chạy `EXPLAIN` hoặc SELECT trên DB dev; không có DDL/DML.",
            "Không dùng `EXPLAIN ANALYZE` trên bảng lớn (nó chạy thật câu lệnh).",
            "Mỗi vấn đề nêu nút kế hoạch cụ thể, không nhận xét chung.",
            "Đề xuất nào cũng kèm cái giá phải trả (ghi chậm, dung lượng, đổi hành vi).",
            "Truy vấn viết lại cho kết quả tương đương, nêu cách kiểm.",
            "Tách rõ phần đã kiểm bằng kế hoạch và phần chỉ là suy đoán.",
        ],
        "example": """**Đúng**
~~~
Seq Scan trên orders (khoảng 2 triệu dòng) vì lọc theo customer_id không có index.
Đề xuất: index (customer_id, created_at). Giá phải trả: chậm hơn khi ghi, thêm dung lượng.
~~~

**Sai**
~~~
Truy vấn chậm, nên thêm index vào mọi cột trong WHERE.
~~~
Không dựa trên kế hoạch, bỏ qua chi phí ghi, index thừa làm hại hơn lợi.
""",
        "pitfalls": [
            "ANALYZE trên bảng lớn hoặc câu lệnh ghi: có thể chạy thật; dùng EXPLAIN thường.",
            "Kết luận từ DB dev ít dữ liệu: kế hoạch có thể khác prod; ghi rõ giới hạn này.",
            "Đề xuất index mà không nói thứ tự cột và lý do.",
            "Tự chạy câu sửa dữ liệu: không làm; chỉ đề xuất trong báo cáo hoặc migration.",
        ],
    },
    "index-advisor": {
        "inputs": [
            "Danh sách truy vấn thường chạy (từ code, log truy vấn chậm) kèm tần suất ước lượng.",
            "Schema bảng và index hiện có: theo skill `schema-guide` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
            "Kết nối DB dev chỉ đọc để xem `\\d` bảng và `EXPLAIN`.",
        ],
        "template": """## Đề xuất index: <bảng>

- Truy vấn nguồn: <vị trí trong code, tần suất>
- Index hiện có: <danh sách>

| # | Index đề xuất (cột, thứ tự, loại) | Truy vấn hưởng lợi | Lợi ích | Chi phí ghi/dung lượng |
|---|---|---|---|---|
| 1 | <(col_a, col_b) btree> | <...> | <giảm quét ...> | <...> |

### Index nên bỏ/trùng lặp
- <index trùng với tiền tố của index khác | không có>

### Migration (trong migrations/)
- Tệp: <migrations/...> | Tạo song song: <có/không + lý do>
- Đường lùi (downgrade): <DROP INDEX ...>

### Kiểm sau khi áp dụng (leader chạy)
- <EXPLAIN kỳ vọng dùng index mới>
""",
        "checklist": [
            "Mỗi index gắn với ít nhất một truy vấn cụ thể có thật.",
            "Thứ tự cột có lý do (cột lọc bằng so sánh bằng đặt trước, cột sắp xếp/khoảng đặt sau).",
            "Đã kiểm không trùng với index hiện có.",
            "Nêu chi phí ghi và dung lượng, không chỉ lợi ích.",
            "Migration có cả upgrade và đường lùi; ưu tiên tạo song song nếu DB hỗ trợ.",
            "Migration chỉ nằm trong `migrations/**`; không chạy migration trên DB.",
        ],
        "example": """**Đúng**
~~~
Truy vấn: WHERE tenant_id = ? AND status = 'open' ORDER BY created_at DESC (chạy mỗi lần mở trang).
Index: (tenant_id, status, created_at DESC). Index (tenant_id) cũ trở nên thừa, đề xuất bỏ sau.
~~~

**Sai**
~~~
CREATE INDEX ON users (name), (email), (status), (created_at);
~~~
Không gắn truy vấn, không nêu chi phí; bốn index đơn lẻ thường không phục vụ truy vấn nhiều điều kiện.
""",
        "pitfalls": [
            "Index cho cột độ phân biệt thấp (cờ đúng/sai) đứng một mình: thường không có lợi.",
            "Quên chi phí ghi trên bảng ghi nhiều: nêu ước lượng.",
            "Tạo index khoá bảng trên prod: dùng tạo song song và để leader quyết thời điểm áp dụng.",
            "Quên đường lùi trong migration.",
        ],
    },
    "pipeline-check": {
        "inputs": [
            "Mô hình/pipeline dbt cần kiểm và target dev (không dùng prod).",
            "Triệu chứng: số liệu nào bất thường, từ khi nào, so với kỳ vọng nào.",
            "Định nghĩa chỉ số: theo skill `metric-definitions` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Kiểm pipeline: <tên pipeline/mô hình>

- Target: <dev> | Lệnh: `dbt compile`, `dbt test`
- Kết quả test: <n đạt / n lỗi>

### Đối soát giữa các tầng
| Tầng | Số dòng | Khoá trùng | Giá trị rỗng bất thường | Ghi chú |
|---|---|---|---|---|
| <nguồn> | <n> | <n> | <cột: n> | <...> |
| <mô hình đích> | <n> | <n> | <cột: n> | <...> |

### Vấn đề
| Mức | Mô hình/cột | Loại (thiếu/trùng/lệch schema/trễ) | Nguyên nhân nghi ngờ | Cách sửa |
|---|---|---|---|---|

### Đối chiếu định nghĩa chỉ số
- <chỉ số>: định nghĩa <khớp/lệch>, căn cứ <...>

### Đã sửa trong dbt/
- <tệp, thay đổi>
""",
        "checklist": [
            "Chỉ chạy với target dev; lệnh nào cũng chỉ trên DB dev.",
            "`dbt compile` và `dbt test` đã chạy, kết quả ghi đủ số đạt/lỗi.",
            "Có đối soát số dòng giữa ít nhất hai tầng liền kề.",
            "Có kiểm khoá trùng và giá trị rỗng ở cột khoá/chỉ số.",
            "Mỗi vấn đề nêu mô hình/cột cụ thể và nguyên nhân nghi ngờ.",
            "Chỉ sửa trong `dbt/**`; không DDL/DML ngoài việc dbt tạo trong target dev.",
        ],
        "example": """**Đúng**
~~~
stg_orders: 10.000 dòng; fct_orders: 10.350 dòng (+350).
Nguyên nhân nghi: join với dim_customer bị nhân dòng do customer_id trùng (12 khoá).
Sửa: dbt/models/dim_customer.sql, bỏ trùng theo updated_at mới nhất; thêm test unique.
~~~

**Sai**
~~~
Số liệu lệch, chắc do dữ liệu nguồn. Đã chạy dbt run trên prod để làm mới.
~~~
Đổ lỗi không bằng chứng và chạm prod, vi phạm quy tắc role.
""",
        "pitfalls": [
            "Chạy `dbt run` mà quên kiểm target: xem `profiles` trỏ dev trước khi chạy.",
            "Chỉ nhìn test đạt mà không đối soát số dòng: test không bắt hết việc nhân dòng.",
            "So sánh số liệu khác múi giờ hoặc khác kỳ: thống nhất trước.",
            "Tự đổi định nghĩa chỉ số cho khớp số: chỉ báo lệch và ghi QUESTIONS.md.",
        ],
    },
    "review-pr": {
        "inputs": [
            "Số hoặc đường dẫn PR cần review.",
            "Mô tả PR, diff (`gh pr view`, `gh pr diff`) và kết quả CI (`gh pr checks`).",
            "Checklist review của team (nếu có trong repo); chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Review PR #<số>: <tiêu đề>

- Tóm tắt thay đổi: <1-2 câu> | CI: <đạt | lỗi ...>
- Khớp yêu cầu/task: <có | thiếu ...>

### Nhận xét
| Mức | Vị trí | Vấn đề | Cách sửa |
|---|---|---|---|
| <Chặn/Nên sửa/Gợi ý> | <file:dòng> | <mô tả> | <đề xuất> |

### Đối chiếu checklist
- Đúng yêu cầu: <đạt/chưa>
- Có test cho hành vi mới: <đạt/chưa>
- Bảo mật (đầu vào, quyền, secret): <đạt/chưa>
- Tương thích API/dữ liệu: <đạt/chưa>
- Phong cách, dễ đọc: <đạt/chưa>

### Kết luận (khuyến nghị, không phải quyết định)
<Đề nghị sửa trước khi merge | Không thấy vấn đề chặn>; người duyệt và merge: leader.
""",
        "checklist": [
            "Đã đọc mô tả, diff đầy đủ và trạng thái CI, không chỉ lướt tiêu đề.",
            "Mỗi nhận xét có mức độ, vị trí file:dòng, vấn đề và cách sửa.",
            "Đã đối chiếu từng mục checklist của team, mục nào chưa kiểm được thì nói rõ.",
            "Nhận xét đăng bằng `gh pr comment` hoặc `gh pr review --comment`.",
            "Không dùng approve, request-changes hay merge; kết luận ghi là khuyến nghị.",
            "Có xét test cho hành vi mới và thay đổi phá vỡ API/dữ liệu.",
        ],
        "example": """**Đúng**
~~~
Mức: Chặn | src/api/orders.py:88 | Truy vấn ghép chuỗi từ tham số `status`, có nguy cơ SQL injection | Dùng tham số hoá (placeholder).
~~~

**Sai**
~~~
LGTM, đã approve và merge.
~~~
Review không có căn cứ, và approve/merge không thuộc quyền của role này.
""",
        "pitfalls": [
            "Nhận xét mơ hồ kiểu 'code chưa đẹp': nêu vị trí và đề xuất cụ thể.",
            "Chỉ xét diff mà bỏ qua file không đổi bị ảnh hưởng (nơi gọi hàm đã đổi chữ ký).",
            "Trộn sở thích phong cách với lỗi thật: đánh dấu mức Gợi ý để không chặn nhầm.",
            "Quên kiểm CI đỏ do lỗi liên quan thay đổi.",
        ],
    },
    "architecture-review": {
        "inputs": [
            "Đề xuất/thay đổi kiến trúc cần rà và mục tiêu của nó.",
            "Mã nguồn và tài liệu liên quan; các ADR đã có trong `docs/adr/`.",
            "Ràng buộc thật của dự án: quy mô, đội ngũ, hạn chót, hạ tầng hiện có.",
        ],
        "template": """# ADR-<số thứ tự>: <quyết định ngắn gọn>

- Trạng thái: <Đề xuất | Chấp nhận | Thay thế bởi ADR-...>
- Ngày: <yyyy-mm-dd>

## Bối cảnh
<vấn đề, ràng buộc thật, cấu trúc hiện tại (module, phụ thuộc)>

## Các lựa chọn đã xét
| Lựa chọn | Ưu | Nhược | Rủi ro |
|---|---|---|---|
| <A> | <...> | <...> | <...> |

## Quyết định
<chọn gì và vì sao, gắn với ràng buộc ở trên>

## Hệ quả
- Tích cực: <...>
- Đánh đổi/nợ kỹ thuật: <...>
- Việc phải làm theo: <...>
- Cách phát hiện nếu quyết định sai: <...>
""",
        "checklist": [
            "Cấu trúc hiện tại được mô tả từ code đã đọc, không từ phỏng đoán.",
            "Có ít nhất hai lựa chọn được so sánh, gồm cả phương án giữ nguyên.",
            "Quyết định gắn với ràng buộc thật của dự án (quy mô, đội, thời gian).",
            "Mỗi lựa chọn nêu đánh đổi và rủi ro, không chỉ ưu điểm.",
            "Hệ quả có cả mặt tiêu cực và việc phải làm tiếp.",
            "Mỗi quyết định một tệp trong `docs/adr/`; không sửa code ngoài scope.",
        ],
        "example": """**Đúng**
~~~
Bối cảnh: 3 dịch vụ cùng ghi vào bảng orders, hay xung đột khoá.
Lựa chọn: (A) giữ nguyên, (B) một dịch vụ sở hữu bảng và các dịch vụ khác gọi API.
Quyết định: B. Đánh đổi: thêm độ trễ một lần gọi mạng; việc theo sau: định nghĩa hợp đồng API.
~~~

**Sai**
~~~
Dùng microservices vì hiện đại và dễ mở rộng.
~~~
Không nêu ràng buộc, lựa chọn thay thế hay đánh đổi; là khẩu hiệu, không phải quyết định.
""",
        "pitfalls": [
            "Thiết kế cho quy mô tưởng tượng: neo vào số liệu và ràng buộc thật.",
            "Chỉ trình bày phương án mình thích: ghi cả phương án giữ nguyên.",
            "Gộp nhiều quyết định vào một ADR: tách mỗi quyết định một tệp.",
            "Quyết định thuộc quyền người dùng/leader mà tự chốt: ghi 'Đề xuất' và hỏi qua QUESTIONS.md.",
        ],
    },
    "release-notes": {
        "inputs": [
            "Phiên bản phát hành và khoảng thời gian/tag so sánh (từ tag trước đến nay).",
            "Danh sách PR/commit đã merge: `gh pr list --state merged` và `git log <tag-trước>..HEAD`.",
            "`CHANGELOG.md` hiện tại để giữ đúng định dạng và thứ tự.",
        ],
        "template": """## [<X.Y.Z>] - <yyyy-mm-dd>

### Thêm mới
- <mô tả theo góc nhìn người dùng> (#<số PR>)

### Thay đổi
- <...> (#<số PR>)

### Sửa lỗi
- <...> (#<số PR>)

### Thay đổi phá vỡ / cần chú ý khi nâng cấp
- <điều gì đổi, người dùng cần làm gì> (#<số PR>)

### Chưa xác nhận (cần người xác nhận)
- <mục không rõ tác động, đã ghi QUESTIONS.md>
""",
        "checklist": [
            "Mọi mục lấy từ PR/commit đã merge có thật trong khoảng phát hành, kèm số PR.",
            "Không có PR nào bị bỏ sót hoặc lặp trong khoảng đã chọn.",
            "Thay đổi phá vỡ được tách riêng, nêu rõ người dùng phải làm gì.",
            "Mỗi dòng viết theo tác động với người dùng, không chép nguyên tiêu đề commit.",
            "Định dạng và thứ tự khớp với `CHANGELOG.md` hiện có; chỉ sửa `CHANGELOG.md`.",
            "Không tạo tag, không phát hành, không commit/push; để leader làm.",
        ],
        "example": """**Đúng**
~~~
### Sửa lỗi
- Sửa lỗi xuất báo cáo trả về tệp rỗng khi danh sách có hơn 1.000 dòng (#123)

### Thay đổi phá vỡ
- Điểm cuối /v1/items đổi tên trường `qty` thành `quantity`; client cần cập nhật (#130)
~~~

**Sai**
~~~
- fix stuff
- refactor foo (WIP)
~~~
Không nói gì với người dùng, không có số PR, lẫn việc nội bộ chưa xong.
""",
        "pitfalls": [
            "Lấy theo ngày thay vì theo tag/commit: dễ sót hoặc lặp PR; dùng khoảng tag rõ ràng.",
            "Chép nguyên tiêu đề commit: viết lại theo tác động cho người dùng.",
            "Giấu thay đổi phá vỡ trong mục chung: tách ra và nêu bước nâng cấp.",
            "Đoán tác động khi không rõ: đưa vào mục 'chưa xác nhận' và hỏi.",
        ],
    },
}
