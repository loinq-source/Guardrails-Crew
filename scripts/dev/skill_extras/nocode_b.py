"""Nội dung chi tiết cho skill role doc, pm, cs."""

EXTRAS = {
    "api-docs": {
        "inputs": [
            "Đặc tả API (OpenAPI/Swagger) và đường dẫn code route liên quan.",
            "Phạm vi: endpoint nào mới hoặc đổi; phiên bản API.",
            "Cách xác thực của API (đọc từ đặc tả/code, không đoán).",
            "Quy ước văn phong: theo skill docs-style-guide nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """# <Tên nhóm endpoint>

> Phiên bản API: <v1>. Nguồn: <đường dẫn đặc tả>, <đường dẫn code route>.

## <METHOD> <đường-dẫn>

<Một câu: endpoint này làm gì, dùng khi nào.>

**Xác thực:** <cách xác thực theo đặc tả>

### Tham số

| Tên | Vị trí (path/query/body) | Kiểu | Bắt buộc | Mô tả |
|-----|--------------------------|------|----------|-------|
| <tên> | <vị trí> | <kiểu> | <có/không> | <mô tả> |

### Ví dụ yêu cầu

~~~bash
curl -X <METHOD> "https://api.example.com/<đường-dẫn>" \\
  -H "Authorization: Bearer <TOKEN_GIẢ>" \\
  -d '<JSON giả>'
~~~

### Ví dụ phản hồi (<mã HTTP>)

~~~json
<JSON giả khớp lược đồ phản hồi>
~~~

### Mã lỗi

| Mã | Khi nào | Thông điệp |
|----|---------|-----------|
| <mã> | <điều kiện> | <thông điệp theo code> |
""",
        "checklist": [
            "Mỗi endpoint trong phạm vi có đủ: mục đích, phương thức + đường dẫn, tham số, ví dụ yêu cầu, ví dụ phản hồi, mã lỗi.",
            "Tên tham số, kiểu, bắt buộc khớp đặc tả và code; chỗ lệch đã ghi QUESTIONS.md.",
            "Mọi giá trị trong ví dụ là dữ liệu giả (example.com, user_123); không có token hay khóa thật.",
            "Mã lỗi liệt kê đều có trong code hoặc đặc tả, không thêm từ trí nhớ.",
            "File nằm trong `docs/api/`; link-check không còn link hỏng.",
        ],
        "example": """**Đúng** (trích):

~~~markdown
## GET /v1/users/{user_id}

Lấy thông tin một người dùng theo mã.

| Tên | Vị trí | Kiểu | Bắt buộc | Mô tả |
|-----|--------|------|----------|-------|
| user_id | path | string | có | Mã người dùng, ví dụ `user_123` |

Lỗi: 404 `user_not_found` khi mã không tồn tại.
~~~

**Sai:** ví dụ có `Authorization: Bearer eyJ...` chép từ log, hoặc ghi lỗi 429 trong khi code không có giới hạn tốc độ. Lý do: lộ secret thật và nêu hành vi không có trong nguồn.
""",
        "pitfalls": [
            "Chép ví dụ từ log hoặc cấu hình: thay bằng giá trị giả ngay từ đầu.",
            "Tin đặc tả mà không đọc code (hoặc ngược lại): đối chiếu cả hai, lệch thì hỏi.",
            "Mô tả lặp tên tham số (`id: là id`): viết ý nghĩa và định dạng.",
            "Bỏ sót mã lỗi và điều kiện sinh ra nó.",
            "Quên chạy lại kiểm link sau khi đổi tên mục.",
        ],
    },
    "user-guide": {
        "inputs": [
            "Người đọc là ai và họ muốn hoàn thành việc gì (một tác vụ mỗi trang).",
            "Đặc tả hoặc code của tính năng để xác minh các bước.",
            "Thuật ngữ: theo skill glossary nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
            "Văn phong: theo skill docs-style-guide nếu đã điền; chưa có thì ghi rõ chưa có chuẩn.",
        ],
        "template": """# <Làm gì: động từ + đối tượng>

**Dành cho:** <người đọc>. **Mục tiêu:** <kết quả họ đạt được>.

## Điều kiện cần

- <quyền, tài khoản, cài đặt phải có trước>

## Các bước

1. <Một hành động, nêu rõ nút/menu theo đúng tên trên giao diện.>
2. <...>
3. <...>

## Kết quả mong đợi

<Người dùng thấy gì khi làm đúng.>

## Lỗi thường gặp

| Dấu hiệu | Nguyên nhân | Cách xử lý |
|----------|-------------|-----------|
| <thông báo/hiện tượng> | <nguyên nhân có căn cứ> | <bước sửa> |

## Xem thêm

- <link tới trang liên quan>
""",
        "checklist": [
            "Một trang chỉ có một tác vụ.",
            "Mỗi bước đánh số và chứa đúng một hành động.",
            "Tên nút/menu khớp code hoặc giao diện hiện tại.",
            "Có đủ: điều kiện cần, kết quả mong đợi, ít nhất một lỗi thường gặp (hoặc ghi rõ chưa có dữ liệu lỗi).",
            "Thuật ngữ nhất quán trong cả trang.",
            "File nằm trong `docs/guides/`; link-check sạch.",
        ],
        "example": """**Đúng** (trích):

~~~markdown
## Các bước
1. Mở **Cài đặt** > **Thông báo**.
2. Bật công tắc **Email tuần**.
3. Chọn **Lưu**.

## Kết quả mong đợi
Hiện thông báo "Đã lưu" và công tắc ở trạng thái bật.
~~~

**Sai:** "Vào cài đặt, bật thông báo rồi lưu lại và kiểm tra xem đã nhận email chưa." Lý do: gộp nhiều hành động vào một câu, không nêu tên nút, không có kết quả kiểm được.
""",
        "pitfalls": [
            "Viết theo cấu trúc code thay vì theo việc người dùng làm.",
            "Gộp nhiều hành động vào một bước: tách ra.",
            "Đoán tên nút: đối chiếu code hoặc tài liệu giao diện, không chắc thì ghi QUESTIONS.md.",
            "Thiếu phần lỗi thường gặp vì chưa có dữ liệu: ghi rõ chưa có, đừng bịa.",
        ],
    },
    "changelog": {
        "inputs": [
            "Mốc phát hành trước (tag hoặc commit) và mốc kết thúc của lần này.",
            "Kết quả `git log` giữa hai mốc (đọc bằng lệnh xem lịch sử git).",
            "Số phiên bản và ngày phát hành do người yêu cầu cung cấp.",
            "Văn phong: theo skill docs-style-guide nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## <phiên bản> - <YYYY-MM-DD>

### Thay đổi phá vỡ

- <Điều gì đổi, ai bị ảnh hưởng.> **Cách chuyển đổi:** <các bước>.

### Tính năng mới

- <Người dùng làm được gì mới.>

### Cải tiến

- <Điều gì tốt hơn, nhanh hơn, dễ dùng hơn.>

### Sửa lỗi

- <Lỗi trước đây thể hiện thế nào, nay đã được sửa.>
""",
        "checklist": [
            "Mọi commit giữa hai mốc đã được xếp vào một mục hoặc bỏ có lý do (nội bộ, không ảnh hưởng người dùng).",
            "Mỗi dòng viết theo góc người dùng, không chép tên commit thô hay tên hàm.",
            "Mỗi thay đổi phá vỡ có cách chuyển đổi cụ thể.",
            "Chỉ sửa `docs/changelog.md`; không đụng `CHANGELOG.md` ở gốc repo.",
            "Mục rỗng thì bỏ, không để tiêu đề trống.",
            "Số phiên bản và ngày lấy từ người yêu cầu, không tự đặt.",
        ],
        "example": """**Đúng:**

~~~markdown
### Sửa lỗi
- Xuất báo cáo không còn bị treo khi bộ lọc không có kết quả.
~~~

**Sai:** `- fix: handle empty list in exportReport()`. Lý do: là tên commit, người dùng cuối không hiểu và không biết tác động.
""",
        "pitfalls": [
            "Chép nguyên commit message: viết lại theo tác động với người dùng.",
            "Bỏ sót thay đổi phá vỡ nằm trong commit tên chung chung: đọc `git show` khi nghi ngờ.",
            "Đoán ngày/phiên bản phát hành: hỏi người yêu cầu.",
            "Sửa nhầm `CHANGELOG.md` gốc: file này thuộc tech lead.",
        ],
    },
    "sprint-report": {
        "inputs": [
            "Số sprint và khoảng ngày bắt đầu/kết thúc.",
            "Quyền đọc ticket qua MCP Jira/Linear của sprint đó.",
            "Khoảng thời gian cho `git log` khớp sprint.",
            "Tiêu chí hoàn thành: theo skill definition-of-done nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """# Báo cáo sprint <số>

**Giai đoạn:** <ngày bắt đầu> đến <ngày kết thúc>.
**Nguồn:** <Jira/Linear, bộ lọc dùng>, lấy lúc <thời điểm>; `git log` <khoảng>.

## Tóm tắt số liệu

| Tổng | Xong | Dở dang | Trễ/kẹt |
|------|------|---------|---------|
| <n> | <n> | <n> | <n> |

## Đã xong

- <TICKET-0001> <tiêu đề>

## Dở dang

- <TICKET-0002> <tiêu đề>: <trạng thái hiện tại>

## Trễ hoặc kẹt

- <TICKET-0003> <tiêu đề>: <nguyên nhân + bằng chứng (link/commit)>

## Rủi ro

- <rủi ro>: <nguồn>; chi tiết ở `docs/reports/risk-log.md`.

## Câu hỏi cần quyết định

- <nếu có, cũng ghi vào QUESTIONS.md>
""",
        "checklist": [
            "Tổng = xong + dở dang + trễ/kẹt, đã đếm lại từ danh sách ticket.",
            "Ghi rõ nguồn và thời điểm lấy số liệu.",
            "Mỗi việc trễ/kẹt có nguyên nhân kèm bằng chứng; chưa rõ thì ghi \"chưa rõ nguyên nhân\".",
            "Không có ticket hay commit nào bịa; mọi mã đều có trong nguồn.",
            "File lưu đúng `docs/reports/sprint-<số>.md`; không sửa ticket.",
            "Đã nhờ subagent report-checker đối chiếu số liệu.",
        ],
        "example": """**Đúng:**

~~~markdown
| Tổng | Xong | Dở dang | Trễ/kẹt |
|------|------|---------|---------|
| 12 | 8 | 3 | 1 |

- TICKET-0003 Đăng nhập SSO: chờ khóa từ đối tác từ 05/12 (comment trong ticket).
~~~

**Sai:** "TICKET-0003 trễ vì dev làm chậm." Lý do: đoán nguyên nhân, không có bằng chứng trong ticket hay commit.
""",
        "pitfalls": [
            "Lấy số từ trí nhớ hoặc báo cáo cũ: đếm lại từ ticket.",
            "Không ghi thời điểm lấy dữ liệu nên số bị lệch mà không ai biết.",
            "Quy lỗi cho người: chỉ nêu sự kiện có dấu vết.",
            "Gộp việc ngoài sprint vào tổng.",
        ],
    },
    "standup-summary": {
        "inputs": [
            "Ngày cần tóm tắt và khoảng 24 giờ qua.",
            "Thay đổi ticket (Jira/Linear qua MCP) và commit trong khoảng đó.",
            "Danh sách thành viên cần tóm tắt (nếu muốn lọc).",
        ],
        "template": """# Standup <YYYY-MM-DD>

**Nguồn:** ticket thay đổi và commit từ <thời điểm> đến <thời điểm>.

## <Tên thành viên>

- **Đã làm:** <TICKET-0001> <việc>, commit <mã ngắn>
- **Sẽ làm:** <việc có trong ticket đang mở>
- **Vướng mắc:** <chỉ khi có dấu vết trong ticket/commit>

## Cần hỏi lại

- <TICKET-0002>: không có thay đổi từ <ngày>, hỏi <tên> tình hình.
""",
        "checklist": [
            "Mỗi mục \"Đã làm\" có ticket hoặc commit tương ứng.",
            "Mục \"Sẽ làm\" lấy từ ticket đang mở, không tự suy diễn kế hoạch.",
            "Việc đứng yên quá 2 ngày hoặc phụ thuộc chưa xong nằm ở \"Cần hỏi lại\", không kết luận là bị kẹt.",
            "Người không có hoạt động ghi \"không có dấu vết\", không bịa việc.",
            "File lưu đúng `docs/reports/standup/<ngày>.md`.",
        ],
        "example": """**Đúng:**

~~~markdown
## Nguyen Van A
- **Đã làm:** TICKET-0001 sửa lỗi phân trang, commit a1b2c3d
- **Sẽ làm:** TICKET-0004 (đang mở)
- **Vướng mắc:** không có dấu vết
~~~

**Sai:** "A có vẻ bị kẹt ở TICKET-0004 vì khó." Lý do: suy đoán; nếu không có thay đổi thì đưa vào \"Cần hỏi lại\".
""",
        "pitfalls": [
            "Điền cho đủ người bằng việc tự nghĩ ra: ghi rõ không có dấu vết.",
            "Kết luận nguyên nhân kẹt: chỉ đánh dấu để hỏi.",
            "Lấy sai khoảng thời gian (múi giờ): ghi thời điểm đầu/cuối.",
            "Ghi đè file ngày trước: mỗi ngày một file.",
        ],
    },
    "risk-log": {
        "inputs": [
            "Nhật ký hiện tại `docs/reports/risk-log.md` (nếu chưa có thì tạo theo khung dưới đây).",
            "Ticket và commit mới kể từ lần rà trước.",
            "Người phụ trách và hạn do người yêu cầu cung cấp hoặc lấy từ ticket; không tự gán.",
            "Tiêu chí hoàn thành: theo skill definition-of-done nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """# Nhật ký rủi ro

Cập nhật lần cuối: <YYYY-MM-DD>.

| Mã | Mô tả | Khả năng | Tác động | Người phụ trách | Hạn xử lý | Trạng thái | Ngày đóng |
|----|-------|----------|----------|-----------------|-----------|-----------|-----------|
| R-001 | <rủi ro + nguồn bằng chứng> | <thấp/vừa/cao> | <thấp/vừa/cao> | <tên> | <YYYY-MM-DD> | <mở/theo dõi/đóng> | <ngày hoặc trống> |

## Ghi chú rà soát

- <YYYY-MM-DD>: <thay đổi gì và dựa vào ticket/commit nào>
""",
        "checklist": [
            "Mỗi rủi ro có đủ: mô tả, khả năng, tác động, người phụ trách, hạn, trạng thái.",
            "Mỗi rủi ro mới hoặc đổi có dẫn nguồn (ticket/commit).",
            "Rủi ro đã đóng vẫn còn trong bảng, có ngày đóng.",
            "Rủi ro cần leader quyết định đã ghi thêm vào QUESTIONS.md.",
            "Chỉ sửa `docs/reports/risk-log.md`; không sửa ticket.",
        ],
        "example": """**Đúng:**

~~~markdown
| R-003 | Thư viện thanh toán sắp hết hỗ trợ (TICKET-0007) | vừa | cao | Tran Thi B | 2026-12-20 | mở | |
~~~

**Sai:** xóa dòng R-002 khi rủi ro đã xử lý xong. Lý do: phải giữ lại, chuyển trạng thái \"đóng\" và ghi ngày đóng.
""",
        "pitfalls": [
            "Xóa rủi ro đã đóng: giữ lại và ghi ngày đóng.",
            "Tự gán người phụ trách hay hạn: hỏi hoặc để trống kèm ghi chú.",
            "Mô tả mơ hồ (\"có thể trễ\"): nêu điều gì, vì sao, bằng chứng.",
            "Đánh giá khả năng/tác động theo cảm tính không ghi căn cứ.",
        ],
    },
    "triage-ticket": {
        "inputs": [
            "Mã ticket hoặc hàng chờ cần xử lý (đọc qua MCP helpdesk, dữ liệu cá nhân đã bị che).",
            "Kết quả known-issues-lookup cho triệu chứng.",
            "Danh sách team phụ trách và định nghĩa mức độ: nếu repo chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md; không tự bịa SLA.",
        ],
        "template": """## Triage <TICKET-0001>

- **Loại:** <lỗi / câu hỏi / yêu cầu tính năng / sự cố bảo mật>
- **Mức độ:** <thấp/vừa/cao/khẩn> - căn cứ: <số người ảnh hưởng, mất dữ liệu hay không, có cách tránh không>
- **Team phụ trách:** <team> - lý do: <...>
- **Lỗi trùng:** <TICKET-xxxx hoặc "chưa thấy">

**Tóm tắt:** <1-2 câu, không có dữ liệu cá nhân>

**Bước tái hiện:**
1. <...>

**Thông tin còn thiếu cần hỏi khách:**
- <phiên bản, thời điểm, thông báo lỗi...>
""",
        "checklist": [
            "Chọn đúng một loại trong bốn loại.",
            "Mức độ có căn cứ ghi rõ (số người, mất dữ liệu, cách tránh).",
            "Đã chạy known-issues-lookup và ghi kết quả.",
            "Tóm tắt và bước tái hiện không chứa email, số điện thoại, tên khách hay dữ liệu thô.",
            "Nghi lộ dữ liệu hoặc bảo mật: mức cao nhất và đã ghi QUESTIONS.md.",
            "Không ghi file nào; kết quả nằm trong câu trả lời.",
        ],
        "example": """**Đúng:**

~~~markdown
- Loại: lỗi
- Mức độ: cao - ít nhất 5 ticket cùng triệu chứng, không có cách tránh
- Team: backend; lỗi trùng: TICKET-0002
- Thiếu: phiên bản ứng dụng, thời điểm xảy ra
~~~

**Sai:** "Khách user_123 (số 090...) báo lỗi, chắc nhẹ." Lý do: nhắc định danh/PII và mức độ không có căn cứ.
""",
        "pitfalls": [
            "Cố khôi phục dữ liệu bị che: không làm.",
            "Gán mức độ theo cảm giác: dùng ảnh hưởng thực tế.",
            "Bỏ qua bước tra lỗi trùng nên chuyển ticket trùng cho team.",
            "Dán nguyên văn nội dung khách vào tóm tắt: viết lại, bỏ định danh.",
        ],
    },
    "known-issues-lookup": {
        "inputs": [
            "Triệu chứng, thông báo lỗi hoặc tên tính năng (đã bỏ dữ liệu cá nhân).",
            "Phiên bản của khách nếu biết.",
        ],
        "template": """## Tra lỗi đã biết: <triệu chứng>

- **Kết quả:** <có lỗi trùng / chưa thấy>
- **Lỗi trùng:** <TICKET-xxxx, link> - trạng thái: <mở/đã sửa>
- **Cách tạm thời:** <bước, hoặc "chưa có">
- **Phiên bản sửa:** <phiên bản, nguồn: commit/tài liệu> hoặc "chưa sửa"
- **Nguồn đã tìm:** <`docs/...`, ticket đã đóng, `git log`>
- **Độ chắc chắn:** <chắc / chỉ gần giống - nêu điểm khác>
""",
        "checklist": [
            "Đã tìm cả ba nguồn: `docs/`, ticket đã đóng, `git log`.",
            "Mỗi lỗi trùng đều có link ticket thật.",
            "Phiên bản sửa dựa trên commit hoặc tài liệu cụ thể.",
            "Không có lỗi trùng thì nói rõ \"chưa thấy\", không đưa cách khắc phục suy đoán.",
            "Trường hợp chỉ gần giống được ghi rõ điểm khác.",
        ],
        "example": """**Đúng:**

~~~markdown
- Kết quả: có lỗi trùng
- Lỗi trùng: TICKET-0002 (đã sửa)
- Cách tạm thời: đăng xuất rồi đăng nhập lại
- Phiên bản sửa: 2.4.1 (commit a1b2c3d)
~~~

**Sai:** "Chắc là lỗi cache, xóa cache sẽ hết." Lý do: không có nguồn, đây là suy đoán trình bày như sự thật.
""",
        "pitfalls": [
            "Khớp theo một từ khóa rồi kết luận: thử cả thông báo lỗi và tên tính năng.",
            "Nhầm lỗi gần giống với lỗi trùng.",
            "Bịa phiên bản sửa: không thấy trong git thì ghi không rõ.",
            "Đưa chi tiết nội bộ (đường dẫn code, tên bảng) vào kết quả định chuyển cho khách.",
        ],
    },
    "reply-draft": {
        "inputs": [
            "Ticket đã triage (dữ liệu cá nhân đã bị che) và kết quả known-issues-lookup.",
            "Điều đã được team xác nhận: cách khắc phục, mốc thời gian.",
            "Giọng thương hiệu, SLA, chính sách (hoàn tiền, bồi thường): chưa có skill nào quy định, nên nói rõ chưa có chuẩn và ghi QUESTIONS.md; không tự bịa.",
        ],
        "template": """**Bản nháp trả lời <TICKET-0001> (chờ người gửi duyệt, chưa gửi)**

---
Chào <cách xưng hô theo ticket>,

<Ghi nhận vấn đề bằng lời của bạn, một câu.>

<Giải pháp hoặc bước tiếp theo, đánh số nếu nhiều bước.>

<Mốc thời gian: chỉ khi team đã xác nhận.>

<Nếu cần thêm thông tin: liệt kê cụ thể.>

Trân trọng,
<tên người gửi>
---

**Ghi chú cho người gửi:** <điều chưa xác nhận, chỗ cần sửa trước khi gửi>
""",
        "checklist": [
            "Có ghi nhận vấn đề, và giải pháp hoặc bước tiếp theo.",
            "Mốc thời gian chỉ xuất hiện khi có xác nhận của team.",
            "Không hứa hoàn tiền, bồi thường, tính năng chưa được xác nhận.",
            "Không có dữ liệu cá nhân, đường dẫn code, tên hệ thống nội bộ.",
            "Có ghi chú cho người gửi nêu điều chưa chắc.",
            "Chỉ trả bản nháp trong cuộc trò chuyện; không tự gửi.",
        ],
        "example": """**Đúng** (trích):

~~~markdown
Chào bạn, mình đã ghi nhận lỗi không đăng nhập được. Bạn thử đăng xuất rồi đăng nhập lại; nếu vẫn lỗi, bạn gửi giúp mình phiên bản ứng dụng nhé.
~~~

**Sai:** "Lỗi sẽ được sửa trong 24 giờ và bạn được hoàn tiền tháng này." Lý do: hứa mốc thời gian và hoàn tiền khi chưa ai xác nhận.
""",
        "pitfalls": [
            "Hứa theo thói quen (\"sớm nhất có thể\", \"trong hôm nay\"): bỏ nếu không có căn cứ.",
            "Lặp lại thông tin cá nhân của khách trong câu trả lời.",
            "Đưa thuật ngữ kỹ thuật nội bộ: dùng lời khách hiểu được.",
            "Không nêu điều còn thiếu để người gửi bổ sung.",
        ],
    },
}
