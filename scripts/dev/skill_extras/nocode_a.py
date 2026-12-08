"""Nội dung chi tiết cho skill tự viết của role ba, ux, da."""

EXTRAS = {
    "write-user-story": {
        "inputs": [
            "Yêu cầu gốc (ticket, tin nhắn, ghi chú) và người đề xuất.",
            "Vai trò người dùng, mục tiêu, giá trị mang lại; thiếu một trong ba thì ghi QUESTIONS.md.",
            "Quy tắc nghiệp vụ, giới hạn đã biết; mẫu story/định nghĩa hoàn thành theo skill story-template và definition-of-done nếu đã điền, chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """# <Tên story>

- Tính năng: <tên-tính-năng>
- Nguồn yêu cầu: <ticket/người đề xuất>

## Story
Là <vai trò>, tôi muốn <việc>, để <lợi ích>.

## Tiêu chí chấp nhận
1. Luồng chính
   - Given <bối cảnh>
   - When <hành động>
   - Then <kết quả quan sát được>
2. Trường hợp biên: Given <...> When <...> Then <...>
3. Trường hợp lỗi: Given <...> When <...> Then <...>

## Ngoài phạm vi
- <việc không làm trong story này>

## Phụ thuộc
- <story/API/quyết định cần có trước>

## Câu hỏi mở
- <câu hỏi, người cần trả lời>
""",
        "checklist": [
            "Story đủ ba vế: vai trò, việc, lợi ích.",
            "Có đủ ba loại tiêu chí: luồng chính, biên, lỗi.",
            "Mỗi Then là kết quả quan sát/kiểm được, không có từ mơ hồ như 'nhanh', 'thân thiện'.",
            "Có mục Ngoài phạm vi và Phụ thuộc (ghi 'không có' nếu trống).",
            "Đủ nhỏ để xong trong một Pull Request; nếu không thì đã tách story.",
            "File nằm ở docs/specs/<tên-tính-năng>/<tên-story>.md.",
            "Chỗ chưa rõ nằm trong Câu hỏi mở/QUESTIONS.md, không bị đoán.",
        ],
        "example": """Đúng:

Là khách đã đăng nhập, tôi muốn đổi mật khẩu, để giữ tài khoản an toàn.
- Given tôi ở trang Hồ sơ, When nhập mật khẩu cũ đúng và mật khẩu mới hợp lệ, Then hệ thống báo thành công và các phiên khác bị đăng xuất.
- Given mật khẩu cũ sai, When bấm Lưu, Then hiện lỗi dưới ô mật khẩu cũ và không đổi gì.

Sai: "Là người dùng, tôi muốn đổi mật khẩu dễ dàng." Thiếu lợi ích, "dễ dàng" không kiểm được, không có tiêu chí lỗi.
""",
        "pitfalls": [
            "Story to như epic: tách theo luồng, mỗi story một Pull Request.",
            "Viết cách làm (dùng bảng nào, gọi API gì) thay vì hành vi: chuyển sang ghi chú cho dev.",
            "Chỉ có luồng thành công: luôn thêm ít nhất một biên và một lỗi.",
            "Tự điền chỗ trống: ghi vào Câu hỏi mở thay vì đoán.",
        ],
    },
    "spec-from-meeting": {
        "inputs": [
            "Biên bản/ghi chú họp (đường dẫn hoặc nội dung), ngày họp, danh sách người dự.",
            "Tên tính-năng để đặt thư mục docs/specs/<tên-tính-năng>/.",
            "Đặc tả cũ nếu có, để biết quyết định mới có đè lên cái cũ không.",
        ],
        "template": """# Đặc tả: <tên tính năng>

- Nguồn: họp <ngày>, người dự: <danh sách>
- Trạng thái: nháp

## Quyết định đã chốt
- D1: <quyết định> (nguồn: <người>, <đoạn biên bản>)

## Yêu cầu
- R1: <hệ thống phải ...> (nguồn: <người>, <đoạn biên bản>)

## Câu hỏi mở
- Q1: <điểm mơ hồ hoặc mâu thuẫn>; người trả lời: <tên>

## Việc phải làm
| Việc | Chủ | Hạn |
|---|---|---|
| <việc> | <tên> | <ngày hoặc chưa nêu> |
""",
        "checklist": [
            "Mọi R và D đều có trích dẫn nguồn (người nói, đoạn biên bản).",
            "Không có nội dung nào không xuất hiện trong biên bản.",
            "Chỗ mơ hồ hoặc mâu thuẫn nằm trong Câu hỏi mở, kèm người trả lời.",
            "Mỗi việc có chủ; chưa có chủ/hạn thì ghi 'chưa nêu', không bịa.",
            "Mã R, D, Q đánh số liên tục, không trùng.",
            "Đã nhờ subagent requirement-checker rà và xử lý các điểm nó nêu.",
            "File lưu ở docs/specs/<tên-tính-năng>/spec.md.",
        ],
        "example": """Đúng: biên bản ghi "An: hạn chế xuất báo cáo tối đa 10.000 dòng" thành R1: Xuất báo cáo tối đa 10.000 dòng (nguồn: An, mục 2). Biên bản không nói quá giới hạn thì làm gì, thế là Q1: Quá 10.000 dòng thì chặn hay cắt?

Sai: viết "R1: Quá 10.000 dòng thì tự chia thành nhiều file." Biên bản không nói điều này, đây là bịa yêu cầu.
""",
        "pitfalls": [
            "Gộp ý kiến cá nhân thành quyết định: chỉ coi là D khi biên bản ghi rõ đã chốt.",
            "Bỏ qua mâu thuẫn giữa hai người: ghi cả hai vào Câu hỏi mở.",
            "Mất truy vết khi viết lại: giữ nguồn ngay cạnh mỗi mục.",
            "Việc không có chủ bị bỏ rơi: để trống thì phải nêu 'chưa nêu'.",
        ],
    },
    "impact-analysis": {
        "inputs": [
            "Mô tả thay đổi yêu cầu (trước và sau) và đặc tả/story liên quan.",
            "Tên khu vực code nghi ngờ (module, API, bảng) nếu biết.",
            "Câu hỏi cần trả lời: ước lượng, hay quyết định có làm không.",
        ],
        "template": """# Phân tích tác động: <tên thay đổi>

- Thay đổi: <mô tả một câu>
- Cách tìm: <từ khoá Grep, đường dẫn Glob, lệnh git log đã dùng>

## Bảng ảnh hưởng
| Lớp | File | Ảnh hưởng | Mức | Độ chắc chắn |
|---|---|---|---|---|
| Giao diện | <đường dẫn> | <chạm gì> | thấp/vừa/cao | đã đọc code / suy đoán |
| API | | | | |
| Dữ liệu/migration | | | | |
| Tích hợp ngoài | | | | |
| Test | | | | |
| Tài liệu | | | | |

## Rủi ro
- <API bị phá vỡ, dữ liệu cũ...>

## Câu hỏi cho tech lead
- <câu hỏi>
""",
        "checklist": [
            "Đủ sáu lớp; lớp không bị chạm ghi rõ 'không thấy ảnh hưởng'.",
            "Mỗi dòng có đường dẫn file có thật trong repo.",
            "Mỗi dòng có mức ảnh hưởng và độ chắc chắn.",
            "Dòng 'suy đoán' có câu hỏi đi kèm để xác minh.",
            "Có nêu cách tìm (từ khoá, lệnh) để người khác lặp lại.",
            "Không sửa code; chỉ ghi vào docs/specs/<tên>/impact.md.",
        ],
        "example": """Đúng: | API | src/api/orders.py | thêm trường 'note' vào phản hồi, client cũ bỏ qua | thấp | đã đọc code |

Sai: "Chắc chỉ sửa vài chỗ ở backend, khoảng 2 ngày." Không có file, không có mức, không nói đã đọc hay đoán, ước lượng không có căn cứ.
""",
        "pitfalls": [
            "Chỉ tìm theo một từ khoá: thử thêm tên cũ, tên trong test, tên trong tài liệu.",
            "Quên test và migration: luôn có dòng riêng cho hai lớp này.",
            "Trình bày suy đoán như sự thật: đánh dấu độ chắc chắn.",
            "Dùng lệnh git ngoài xem lịch sử: chỉ log/show/diff/blame; cần hơn thì ghi QUESTIONS.md.",
        ],
    },
    "design-review": {
        "inputs": [
            "Liên kết Figma của màn hình/component và đường dẫn code tương ứng.",
            "Địa chỉ trang đang chạy nếu có (xem qua trình duyệt).",
            "Chuẩn design system theo skill company-design-system nếu đã điền, chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """# Review thiết kế: <màn hình/component>

- Figma: <liên kết>
- Code: <đường dẫn>
- Đã xem ở: 375 / 768 / 1440 px

## Chỗ lệch thiết kế
| Mức | Vị trí | Thiết kế | Thực tế | Đề xuất |
|---|---|---|---|---|
| cao/vừa/thấp | <phần tử> | <giá trị> | <giá trị> | <cách sửa> |

## Trạng thái
- [ ] hover  - [ ] focus  - [ ] lỗi  - [ ] rỗng  - [ ] đang tải

## Accessibility
- Tương phản AA: <đạt/không, cặp màu>
- Bàn phím: <thứ tự Tab, focus thấy rõ>
- Nhãn aria: <thiếu ở đâu>

## Việc cho role Frontend
- <chuyển vào QUESTIONS.md>
""",
        "checklist": [
            "Mỗi lệch có vị trí cụ thể, giá trị thiết kế và giá trị thực tế.",
            "Đã đối chiếu cả ba độ rộng 375/768/1440.",
            "Đã kiểm hover, focus, lỗi, rỗng.",
            "Có kết luận tương phản AA kèm cặp màu cụ thể.",
            "Đã thử thao tác bằng bàn phím.",
            "Việc sửa logic frontend nằm trong QUESTIONS.md, không tự sửa.",
            "Báo cáo lưu trong design/, không sửa file ngoài design/ và frontend/src/styles/.",
        ],
        "example": """Đúng: | vừa | nút Gửi, form liên hệ | padding 12px (Figma) | 8px (code) | đổi theo token khoảng cách đã có |

Sai: "Nút trông hơi nhỏ, nên chỉnh lại." Không nói giá trị lệch bao nhiêu, ở đâu, dựa vào đâu.
""",
        "pitfalls": [
            "Nhận xét cảm tính: luôn kèm giá trị thiết kế và giá trị thực tế.",
            "Chỉ xem một độ rộng: kiểm đủ ba mốc.",
            "Bỏ trạng thái ít gặp (lỗi, rỗng): lập sẵn danh sách trạng thái.",
            "Tự sửa code giao diện: ngoài scope, chuyển qua QUESTIONS.md.",
        ],
    },
    "design-tokens-sync": {
        "inputs": [
            "Variable Figma (đọc qua Figma MCP) và liên kết file Figma.",
            "File token hiện có trong frontend/src/styles/ (JSON $value/$type hoặc biến CSS).",
            "Quy ước đặt tên token theo skill company-design-system nếu đã điền, chưa có thì giữ cách đặt tên hiện có và ghi QUESTIONS.md.",
        ],
        "template": """# Thay đổi token <ngày>

Nguồn: <liên kết Figma>

## Bảng khác biệt
| Hành động | Token | Giá trị cũ | Giá trị mới |
|---|---|---|---|
| thêm | <tên> | - | <giá trị> |
| đổi giá trị | <tên> | <cũ> | <mới> |
| xoá/đổi tên | <tên> | <cũ> | <mới> |

## Cần leader duyệt (đã ghi QUESTIONS.md)
- <token xoá/đổi tên đang được dùng ở: đường dẫn>

## Ví dụ token
~~~json
{ "<nhóm>": { "<tên>": { "$value": "<giá trị>", "$type": "<kiểu>" } } }
~~~
""",
        "checklist": [
            "Mỗi token thay đổi có đúng một dòng trong bảng khác biệt.",
            "Token xoá/đổi tên đã Grep nơi dùng và ghi QUESTIONS.md để leader duyệt.",
            "File token vẫn đúng định dạng, không trùng tên (hook token-validate không báo lỗi).",
            "Tham chiếu giữa token trỏ tới token có tồn tại.",
            "Chỉ sửa trong frontend/src/styles/ và design/.",
            "Đã thêm tóm tắt vào design/tokens-changelog.md.",
        ],
        "example": """Đúng: đổi "color.brand.primary" từ <giá trị cũ> sang <giá trị mới>, ghi dòng 'đổi giá trị' vào changelog, không đụng tên token.

Sai: đổi tên "color.brand.primary" thành "color.main" cho gọn mà không kiểm chỗ dùng. Code đang tham chiếu tên cũ sẽ vỡ; việc này phải qua leader.
""",
        "pitfalls": [
            "Đổi tên/xoá token đang dùng: Grep chỗ dùng trước, ghi QUESTIONS.md.",
            "Sửa tay giá trị lệch Figma: Figma là nguồn, đồng bộ theo Figma.",
            "Bỏ qua lỗi hook token-validate: sửa tới khi hết lỗi.",
            "Quên changelog: mỗi lần đồng bộ đều ghi.",
        ],
    },
    "ux-copy": {
        "inputs": [
            "Màn hình, hành động của người dùng và ngữ cảnh (lỗi gì, ở bước nào).",
            "Giọng văn thương hiệu theo skill company-design-system nếu đã điền, chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
            "Giới hạn độ dài ký tự của giao diện, nếu có.",
            "Thuật ngữ thống nhất theo skill glossary nếu có.",
        ],
        "template": """# Chữ giao diện: <màn hình>

Giọng văn: <theo skill company-design-system / chưa có chuẩn>

| Vị trí | Loại | Phương án A | Phương án B | Khuyến nghị | Tối đa |
|---|---|---|---|---|---|
| <vị trí> | nút/lỗi/hướng dẫn | <chữ> | <chữ> | A/B vì <lý do> | <số ký tự> |

## Thông báo lỗi (chuyện gì, vì sao, làm gì tiếp)
- <tình huống>: <chuyện gì xảy ra>. <vì sao>. <việc người dùng làm tiếp>.
""",
        "checklist": [
            "Mỗi chỗ có đúng 2 phương án và một khuyến nghị kèm lý do.",
            "Nhãn nút bắt đầu bằng động từ cụ thể, không dùng 'OK', 'Submit' chung chung.",
            "Mỗi thông báo lỗi nói đủ: chuyện gì, vì sao, làm gì tiếp.",
            "Không có câu đổ lỗi người dùng ('Bạn nhập sai').",
            "Phương án nằm trong giới hạn độ dài đã ghi.",
            "Thuật ngữ nhất quán giữa các chỗ.",
            "Lưu ở design/copy/<màn-hình>.md; không sửa chuỗi trong code.",
        ],
        "example": """Đúng: Lỗi: "Chưa lưu được hồ sơ vì mất kết nối. Kiểm tra mạng rồi bấm Thử lại." Nút: "Thử lại".

Sai: "Lỗi! Bạn nhập sai dữ liệu." Không nói lỗi gì, ở đâu, làm gì tiếp, lại đổ lỗi cho người dùng.
""",
        "pitfalls": [
            "Nhãn nút chung chung: dùng động từ gắn với kết quả ('Lưu hồ sơ').",
            "Thông báo lỗi chỉ có mã: thêm cách xử lý.",
            "Sửa thẳng chuỗi trong code: ngoài scope, ghi bảng chữ để Frontend áp dụng.",
            "Một chỗ dùng nhiều từ cho cùng khái niệm: đối chiếu thuật ngữ thống nhất.",
        ],
    },
    "sql-analysis": {
        "inputs": [
            "Câu hỏi cần trả lời, khoảng thời gian, múi giờ.",
            "Định nghĩa chỉ số theo skill metric-definitions nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
            "Tên bảng/cột theo skill schema-guide nếu đã điền; chưa có thì khám phá schema qua MCP kho dữ liệu và ghi rõ là suy ra.",
            "Quyền truy vấn qua MCP kho dữ liệu (chỉ đọc).",
        ],
        "template": """# Phân tích: <chủ đề>

- Câu hỏi: <...>
- Khoảng thời gian / múi giờ: <...>
- Định nghĩa chỉ số: <liên kết hoặc 'chưa có chuẩn, xem QUESTIONS.md'>

## Truy vấn
~~~sql
SELECT <cột đã tổng hợp>
FROM <bảng>
WHERE <điều kiện>
GROUP BY <...>
LIMIT 100
~~~

## Kiểm tra kết quả
- Số dòng: <n>; null: <...>; trùng lặp: <...>
- Đối chiếu nguồn khác: <có/không, kết quả>

## Kết luận
<một đến ba câu, kèm con số>

## Giả định và giới hạn
- <giả định>
""",
        "checklist": [
            "Chỉ một câu lệnh đọc (SELECT/WITH), kết thúc bằng LIMIT.",
            "Không đụng bảng/cột dữ liệu cá nhân chưa ẩn danh; không đọc data/raw hay thư mục pii.",
            "Khoảng thời gian và múi giờ ghi rõ, trùng với câu hỏi.",
            "Đã ghi số dòng, null, trùng lặp.",
            "Kết luận có con số và khớp với kết quả truy vấn.",
            "Giả định và điều chưa chắc nằm trong mục riêng.",
            "Lưu trong analytics/<chủ-đề>/.",
        ],
        "example": """Đúng:
~~~sql
SELECT DATE(created_at) AS ngay, COUNT(*) AS so_don
FROM orders_example
WHERE created_at >= '2025-01-01'
GROUP BY 1
LIMIT 100
~~~

Sai: SELECT * FROM users_example (không LIMIT, lấy cột cá nhân, không tổng hợp); hoặc hai câu lệnh cách nhau dấu chấm phẩy.
""",
        "pitfalls": [
            "Quên LIMIT hoặc chạy nhiều câu lệnh: hook sẽ chặn, viết lại thành một câu.",
            "Đếm trùng do join: so số dòng trước và sau join.",
            "Lệch múi giờ ở ranh giới ngày: ghi rõ múi giờ.",
            "Kết luận vượt quá dữ liệu: nêu giới hạn, không suy rộng.",
        ],
    },
    "build-dashboard": {
        "inputs": [
            "Kết quả truy vấn đã chốt và đã kiểm (tệp trong analytics/ hoặc bảng đã tổng hợp).",
            "Người xem và câu hỏi họ cần trả lời.",
            "Định nghĩa chỉ số theo skill metric-definitions nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """# Kế hoạch dashboard: <tên>

- Người xem / câu hỏi: <...>
- Nguồn số liệu: <truy vấn, ngày chạy>
- Tệp: analytics/dashboards/<tên>.html

| Khối | Tiêu đề (điều nó cho thấy) | Loại | Đơn vị | Khoảng thời gian | Nguồn |
|---|---|---|---|---|---|
| <KPI/biểu đồ/bảng> | <câu khẳng định> | đường/cột/bảng | <đơn vị> | <từ - đến> | <truy vấn> |

## Bộ lọc
- <tên lọc>: <các giá trị>

## Dữ liệu nhúng
Chỉ số đã tổng hợp theo <chiều>, không có dòng cá nhân.
""",
        "checklist": [
            "Mọi con số trong HTML lấy từ kết quả truy vấn đã chốt, không bịa.",
            "Mỗi biểu đồ có tiêu đề nói điều nó cho thấy, đơn vị và khoảng thời gian.",
            "Loại biểu đồ hợp dữ liệu (xu hướng dùng đường, so sánh dùng cột).",
            "Dữ liệu nhúng chỉ gồm số đã tổng hợp; không có id/tên/liên hệ cá nhân.",
            "Tệp tự chứa, mở bằng trình duyệt không cần máy chủ hay kết nối ngoài.",
            "Lưu ở analytics/dashboards/<tên>.html.",
            "Đã nhờ subagent metric-checker kiểm lại số.",
        ],
        "example": """Đúng: tiêu đề "Số đơn theo ngày giảm sau 15/03", biểu đồ đường, đơn vị: đơn, khoảng: 01/03 - 31/03, dữ liệu 31 điểm đã tổng hợp.

Sai: tiêu đề "Biểu đồ 1", dữ liệu nhúng có cột user_123, user_124 (dòng cá nhân), con số gõ tay chưa khớp truy vấn.
""",
        "pitfalls": [
            "Nhúng dữ liệu thô cho tiện: tổng hợp trước khi nhúng.",
            "Tiêu đề chỉ gọi tên: viết thành câu nêu điều cần thấy.",
            "Biểu đồ tròn cho nhiều nhóm: dùng cột.",
            "Gõ tay số liệu: sinh từ kết quả truy vấn rồi mới kiểm lại.",
        ],
    },
    "metric-definition": {
        "inputs": [
            "Tên chỉ số và câu hỏi nghiệp vụ nó trả lời.",
            "Các nơi đang tính chỉ số này (báo cáo, dashboard, truy vấn) nếu có.",
            "Bảng/cột nguồn theo skill schema-guide nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
            "Danh sách chỉ số hiện có theo skill metric-definitions nếu đã điền.",
        ],
        "template": """# Chỉ số: <tên>

- Mô tả: <một câu bằng lời>
- Chủ sở hữu: <tên hoặc 'chưa có, chờ leader'>
- Đơn vị: <đơn vị>

## Công thức
- Tử số: <...>
- Mẫu số: <... hoặc 'không có'>
- Bộ lọc: <điều kiện loại trừ>
- Múi giờ: <...>
- Xử lý null: <bỏ qua / tính 0 / ...>

## Nguồn
- Bảng/cột: <...>

## Truy vấn mẫu
~~~sql
SELECT <công thức>
FROM <bảng>
WHERE <bộ lọc>
LIMIT 100
~~~

## Định nghĩa đang trùng hoặc mâu thuẫn
| Nơi dùng | Cách tính | Khác biệt |
|---|---|---|

## Đề xuất thống nhất (leader quyết định)
- <đề xuất>
""",
        "checklist": [
            "Có mô tả bằng lời và công thức chính xác.",
            "Tử số, mẫu số, bộ lọc, múi giờ, xử lý null đều được ghi (không có thì ghi 'không có').",
            "Có bảng/cột nguồn và truy vấn mẫu kết thúc bằng LIMIT.",
            "Các định nghĩa trùng/mâu thuẫn được liệt kê, mỗi nơi một dòng.",
            "Phần đề xuất ghi rõ quyết định thuộc leader.",
            "Lưu ở analytics/metrics/<tên-chỉ-số>.md.",
        ],
        "example": """Đúng: "Tỷ lệ huỷ đơn = số đơn có trạng thái 'cancelled' / tổng đơn tạo trong kỳ, múi giờ UTC+7, loại đơn thử nghiệm, đơn lỗi null trạng thái bị bỏ qua." (bảng giả orders_example)

Sai: "Tỷ lệ huỷ đơn là số đơn bị huỷ chia cho số đơn." Không rõ kỳ, múi giờ, loại trừ, nguồn.
""",
        "pitfalls": [
            "Định nghĩa mơ hồ: ghi cụ thể tử số, mẫu số, bộ lọc.",
            "Tự quyết bản thống nhất: chỉ đề xuất, leader duyệt.",
            "Bịa tên bảng/cột: chưa rõ thì ghi QUESTIONS.md.",
            "Truy vấn mẫu thiếu LIMIT hoặc đụng dữ liệu cá nhân: sửa lại trước khi lưu.",
        ],
    },
}
