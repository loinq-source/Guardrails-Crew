"""Nội dung chi tiết cho skill của backend, frontend, mobile, qa.

Ví dụ mã chỉ minh hoạ nguyên tắc, theo framework của dự án; dữ liệu đều là giả.
"""

EXTRAS = {
    # ------------------------------------------------------------------ backend
    "new-endpoint": {
        "inputs": [
            "Yêu cầu: phương thức, đường dẫn, ai được gọi, dữ liệu vào/ra, mã lỗi cần có.",
            "Một endpoint tương tự trong `backend/` để làm mẫu (route, schema, service, test).",
            "Chuẩn đặt tên, phân trang, định dạng lỗi: theo skill `api-style-guide` và `error-codes` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi vào QUESTIONS.md.",
            "Quy ước cấu trúc thư mục, xác thực, ghi log: theo skill `backend-conventions` nếu đã điền; chưa có thì ghi QUESTIONS.md.",
        ],
        "template": """## Endpoint: <METHOD> <đường-dẫn>

- Mục đích: <một câu>
- Xác thực/quyền: <ai được gọi, theo cơ chế sẵn có của dự án>
- Request: <trường, kiểu, bắt buộc/tuỳ chọn, giới hạn>
- Response thành công: <mã HTTP, trường trả về>
- Lỗi: <tình huống> -> <mã HTTP + mã lỗi theo error-codes>
- Tệp đã thêm/sửa: <route>, <schema>, <service>, <test>
- Thay đổi phá vỡ API: <không | có: mô tả, đã ghi QUESTIONS.md>
- Đã chạy: <lệnh ruff>, <lệnh pytest> -> <kết quả>
- Câu hỏi còn mở: <không | xem QUESTIONS.md>""",
        "checklist": [
            "Route mỏng: chỉ nhận request, gọi service, trả response; không chứa logic nghiệp vụ.",
            "Schema request và response khai báo rõ kiểu, trường bắt buộc, giới hạn.",
            "Có test cho trường hợp thường, ít nhất một biên (rỗng/trùng/lớn nhất) và ít nhất một lỗi.",
            "Mã lỗi lấy từ `error-codes` nếu đã điền; nếu chưa có chuẩn thì đã ghi QUESTIONS.md.",
            "Kiểm quyền ở endpoint, không tin dữ liệu người dùng gửi lên.",
            "Mọi thay đổi nằm trong `backend/**`; không đọc hay sửa `.env*`.",
            "`ruff` và `pytest` của module vừa sửa đều xanh; đã chạy `/verify`.",
        ],
        "example": """**Đúng** (ví dụ minh hoạ, theo framework của dự án):

~~~python
# route mỏng
def get_order(order_id: int):
    return order_service.get_order(order_id)   # logic nằm trong service

# service
def get_order(order_id: int):
    order = repo.find(order_id)
    if order is None:
        raise NotFound("ORDER_NOT_FOUND")      # mã lấy từ error-codes
    return order
~~~

Test: `test_get_order_ok`, `test_get_order_not_found`, `test_get_order_invalid_id`.

**Sai**: viết truy vấn DB và tính tiền ngay trong route, chỉ có test "trả 200". Lý do: không tái dùng được, không test được từng lớp và không kiểm được đường lỗi.""",
        "pitfalls": [
            "Tự đặt mã lỗi/định dạng phân trang khi dự án chưa có chuẩn: ghi QUESTIONS.md thay vì tự quyết.",
            "Đổi tên/kiểu trường của endpoint đang dùng: là thay đổi phá vỡ, chạy `/role-backend:api-contract` và báo leader.",
            "Chỉ test đường thành công: luôn thêm ít nhất một test lỗi và một biên.",
            "Trả nguyên đối tượng DB ra response: dễ lộ trường nhạy cảm, hãy trả qua schema response.",
            "Dùng dữ liệu thật trong test: chỉ dùng dữ liệu giả.",
        ],
    },
    "db-migration": {
        "inputs": [
            "Mô tả thay đổi schema: bảng/cột/chỉ mục nào, kiểu dữ liệu, có null không, giá trị mặc định.",
            "Migration hiện có gần nhất (đọc để nối đúng chuỗi và theo cùng phong cách).",
            "Việc có phá huỷ dữ liệu hay không (xoá cột/bảng, thu hẹp kiểu): nếu có phải có duyệt của leader.",
            "Chuẩn đặt tên migration, xử lý dữ liệu lớn: theo skill `backend-conventions` nếu đã điền; chưa có thì ghi rõ chưa có chuẩn vào QUESTIONS.md.",
        ],
        "template": """## Migration: <mô-tả-ngắn-đúng-thay-đổi>

- Tệp: <đường dẫn migration trong backend/>
- Upgrade: <thao tác>
- Downgrade: <thao tác đảo ngược; nếu không đảo ngược được hoàn toàn thì nêu phần mất>
- Phá huỷ dữ liệu: <không | có: tách migration riêng, đã ghi QUESTIONS.md chờ leader>
- Dữ liệu sẵn có: <cột mới có mặc định/cho phép null | cách điền dữ liệu cũ>
- Đã chạy trên DB dev: alembic upgrade -> <kết quả>
- Test: <tên test chạy migration trên DB trống>
- Không chạy: alembic downgrade (bị cấm cho role này)""",
        "checklist": [
            "Có cả `upgrade` và `downgrade`, downgrade thật sự đảo ngược upgrade.",
            "Tên migration mô tả đúng một thay đổi.",
            "Thay đổi phá huỷ (xoá cột/bảng) nằm trong migration riêng và đã ghi QUESTIONS.md.",
            "Cột NOT NULL thêm vào bảng có dữ liệu thì có giá trị mặc định hoặc bước điền dữ liệu.",
            "Chỉ chạy `alembic upgrade` trên DB dev; không chạy `downgrade`, không đụng DB thật.",
            "Có test chạy migration trên DB trống và xanh.",
            "Không đọc/ghi `.env*`, không dán chuỗi kết nối vào tệp nào.",
        ],
        "example": """**Đúng** (ví dụ minh hoạ, theo công cụ của dự án):

~~~python
def upgrade():
    op.add_column("orders", sa.Column("note", sa.Text(), nullable=True))

def downgrade():
    op.drop_column("orders", "note")
~~~

Thêm cột cho phép null: an toàn, không cần duyệt.

**Sai**: một migration vừa đổi tên cột `total` thành `amount` vừa xoá bảng `old_orders`, `downgrade` chỉ ghi `pass`. Lý do: trộn thay đổi phá huỷ, không có đường lùi và dễ mất dữ liệu.""",
        "pitfalls": [
            "Để `downgrade` trống hoặc `pass`: luôn viết thật, kể cả khi bạn không chạy nó.",
            "Thêm cột NOT NULL không mặc định vào bảng đã có dòng: migration sẽ hỏng trên dữ liệu thật.",
            "Gộp nhiều thay đổi vào một migration: tách ra để dễ lùi và dễ review.",
            "Muốn thử `alembic downgrade` cho chắc: bị cấm; kiểm bằng test trên DB trống và nhờ leader.",
        ],
    },
    "api-contract": {
        "inputs": [
            "Tài liệu OpenAPI đã commit (đường dẫn trong repo) và cách xuất OpenAPI từ code hiện tại.",
            "Danh sách endpoint vừa sửa (từ diff).",
            "Quy ước phiên bản/chính sách tương thích ngược: theo skill `api-style-guide` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Đối chiếu hợp đồng API

- Nguồn so: <OpenAPI đã commit> với <OpenAPI xuất từ code>

| Endpoint | Thay đổi | Loại | Ảnh hưởng client |
|---|---|---|---|
| <METHOD đường-dẫn> | <thêm trường x | đổi kiểu y | xoá z> | <an toàn | phá vỡ> | <không | frontend/mobile cần cập nhật> |

- Thay đổi phá vỡ: <không | có, đã ghi QUESTIONS.md để leader quyết>
- Tài liệu API đã cập nhật: <có/không, tệp>""",
        "checklist": [
            "Đã xuất OpenAPI từ code và so với bản đã commit, không so theo trí nhớ.",
            "Mọi endpoint trong diff đều có dòng trong bảng, kể cả khi 'không đổi'.",
            "Thêm trường tuỳ chọn/thêm endpoint được xếp 'an toàn'; đổi kiểu, xoá trường, đổi đường dẫn, thêm trường bắt buộc được xếp 'phá vỡ'.",
            "Mỗi thay đổi phá vỡ đã có trong mô tả PR và QUESTIONS.md.",
            "Tài liệu API khớp code sau khi cập nhật (xuất lại và so lần nữa không còn khác biệt ngoài ý muốn).",
            "Chỉ sửa trong `backend/**`; không sửa client frontend/mobile, chỉ báo ảnh hưởng.",
        ],
        "example": """**Đúng** (dữ liệu giả):

| Endpoint | Thay đổi | Loại | Ảnh hưởng client |
|---|---|---|---|
| GET /items | thêm trường tuỳ chọn `tags` | an toàn | không |
| GET /items/{id} | `price` từ số nguyên sang chuỗi | phá vỡ | frontend/mobile phải sửa |

Dòng thứ hai kèm mục trong QUESTIONS.md: "Đổi kiểu `price`: cần leader quyết lộ trình".

**Sai**: ghi "đã kiểm, không có gì phá vỡ" mà không xuất OpenAPI để so. Lý do: không có bằng chứng, dễ bỏ sót trường bị đổi kiểu.""",
        "pitfalls": [
            "Coi thêm trường bắt buộc vào request là an toàn: client cũ sẽ lỗi, đây là phá vỡ.",
            "Chỉ so đường dẫn mà quên kiểu dữ liệu và mã lỗi trả về.",
            "Quên báo cho frontend/mobile: ghi rõ ảnh hưởng để họ chạy `api-client-sync`.",
            "Sửa tài liệu cho khớp code mà không hỏi, dù code mới là chỗ sai: nếu nghi code sai hợp đồng, ghi QUESTIONS.md.",
        ],
    },
    # ----------------------------------------------------------------- frontend
    "new-component": {
        "inputs": [
            "Yêu cầu: component làm gì, nhận prop nào, có những trạng thái nào (mặc định, tải, lỗi, rỗng, vô hiệu).",
            "Component/token có sẵn trong `frontend/` có thể dùng lại hoặc ghép.",
            "Quy tắc giao diện: theo skill `company-design-system` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
            "Quy ước code, đặt tên, cấu trúc thư mục: theo skill `frontend-conventions` nếu đã điền; chưa có thì ghi QUESTIONS.md.",
        ],
        "template": """## Component: <TênComponent>

- Vị trí: <frontend/đường-dẫn>
- Prop: <tên: kiểu, bắt buộc/tuỳ chọn, mặc định>
- Trạng thái xử lý: <mặc định | tải | lỗi | rỗng | vô hiệu>
- Tái dùng: <component/token đã dùng>; viết mới vì: <lý do>
- Story: <tên các story>
- Test: <render, tương tác chính, lỗi/rỗng>
- A11y: <kết quả /role-frontend:a11y-check>
- Đã chạy: <lint>, <test> -> <kết quả>""",
        "checklist": [
            "Đã tìm và dùng lại component/token có sẵn trước khi viết mới.",
            "Màu, khoảng cách, cỡ chữ lấy từ token; không viết cứng giá trị khi đã có token.",
            "Có story cho trạng thái mặc định và ít nhất lỗi/rỗng.",
            "Có test cho render, tương tác chính và trạng thái lỗi/rỗng.",
            "Đã chạy `/role-frontend:a11y-check` và không còn lỗi mức cao.",
            "Không thêm thư viện mới (lệnh cài gói bị chặn); cần thì ghi QUESTIONS.md.",
            "Lint và test liên quan xanh; đã chạy `/verify`.",
        ],
        "example": """**Đúng** (ví dụ minh hoạ, theo framework của dự án):

~~~tsx
export function EmptyState({ title, action }: { title: string; action?: ReactNode }) {
  return (
    <section aria-live="polite">
      <h2>{title}</h2>
      {action}
    </section>
  );
}
~~~

Story: `Default`, `WithAction`. Test: hiển thị tiêu đề; có nút khi truyền `action`.

**Sai**: nút `<div onClick>` màu `#3a7bd5` viết cứng, không story, test chỉ "render không lỗi". Lý do: không focus được bằng bàn phím, lệch design system, test không kiểm hành vi.""",
        "pitfalls": [
            "Viết mới thứ đã có sẵn: tìm trong thư mục component trước.",
            "Chỉ làm trạng thái đẹp: quên trạng thái tải, lỗi, rỗng.",
            "Dùng thẻ không đúng ngữ nghĩa (div làm nút): dùng đúng thẻ để có bàn phím và aria miễn phí.",
            "Thêm thư viện để làm nhanh: bị chặn và cần duyệt, ghi QUESTIONS.md.",
        ],
    },
    "a11y-check": {
        "inputs": [
            "Trang hoặc component cần kiểm, và cách mở nó (story, đường dẫn trang).",
            "Công cụ kiểm tự động sẵn có trong dự án (nếu có) và lệnh chạy lint/test.",
            "Mức chuẩn cần đạt: WCAG AA; quy tắc riêng của công ty theo skill `company-design-system` nếu đã điền, chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Báo cáo a11y: <trang/component>

| # | Mức | Vị trí | Vấn đề | Cách sửa | Trạng thái |
|---|---|---|---|---|---|
| 1 | <cao|trung bình|thấp> | <tệp:dòng> | <mô tả> | <cách sửa> | <đã sửa|còn lại> |

- Bàn phím: <đi hết chức năng bằng Tab/Enter/Space/Esc: đạt|không, bước lỗi>
- Focus: <thấy rõ, đúng thứ tự: đạt|không>
- Tương phản: <cặp màu, tỉ lệ, đạt AA hay không>
- Aria/ảnh: <nhãn, vai trò, alt>
- Còn lại cần quyết: <không | xem QUESTIONS.md>""",
        "checklist": [
            "Mọi ảnh có nội dung đều có văn bản thay thế; ảnh trang trí để alt rỗng.",
            "Mọi ô nhập có nhãn gắn đúng; nút chỉ có biểu tượng có tên truy cập.",
            "Văn bản thường đạt tỉ lệ tương phản tối thiểu 4.5:1, chữ lớn 3:1.",
            "Toàn bộ chức năng thao tác được chỉ bằng bàn phím, không bị kẹt focus.",
            "Thứ tự focus khớp thứ tự đọc và focus luôn thấy rõ.",
            "Modal/menu đóng được bằng Esc và trả focus về chỗ mở.",
            "Lỗi mức cao đã sửa trong `frontend/`; lỗi còn lại ghi trong báo cáo.",
        ],
        "example": """**Đúng** (dữ liệu giả):

| # | Mức | Vị trí | Vấn đề | Cách sửa | Trạng thái |
|---|---|---|---|---|---|
| 1 | cao | SearchBar.tsx:14 | Nút kính lúp không có tên truy cập | thêm `aria-label="Tìm kiếm"` | đã sửa |
| 2 | trung bình | Badge.tsx:8 | Chữ xám nhạt tỉ lệ 2.8:1 | dùng token màu đậm hơn | còn lại, chờ design |

**Sai**: "Giao diện ổn, chắc không có lỗi a11y." Lý do: không có bước kiểm cụ thể (bàn phím, tương phản) nên không kiểm chứng được.""",
        "pitfalls": [
            "Chỉ dựa công cụ tự động: nó không bắt hết lỗi thứ tự focus và bẫy bàn phím, hãy tự đi bằng Tab.",
            "Thêm `aria-*` bừa bãi: thẻ đúng ngữ nghĩa trước, aria chỉ để bổ sung.",
            "Chỉ dựa vào màu để báo lỗi: thêm chữ hoặc biểu tượng.",
            "Sửa màu ngoài token để đạt tương phản: ghi QUESTIONS.md để design quyết thay vì tự đổi.",
        ],
    },
    "api-client-sync": {
        "inputs": [
            "Đường dẫn OpenAPI của backend (chỉ đọc) và phiên bản/thay đổi vừa có.",
            "Công cụ/lệnh sinh client mà dự án đã dùng (xem `package.json`, tài liệu trong `frontend/`).",
            "Danh sách nơi gọi API trong `frontend/` có thể bị ảnh hưởng.",
        ],
        "template": """## Đồng bộ client API

- OpenAPI nguồn: <đường dẫn>
- Lệnh sinh client: <lệnh của dự án>
- Tệp client thay đổi: <danh sách>
- Thay đổi API ảnh hưởng: <endpoint: thêm|đổi|xoá>
- Chỗ gọi đã sửa: <tệp: lý do>
- OpenAPI thiếu/sai: <không | mô tả, đã ghi QUESTIONS.md>
- Đã chạy: <typecheck>, <test> -> <kết quả>""",
        "checklist": [
            "Chỉ đọc OpenAPI của backend, không sửa gì ngoài `frontend/**`.",
            "Client được sinh bằng đúng lệnh của dự án, không sửa tay tệp sinh tự động.",
            "Mọi chỗ gọi endpoint bị đổi/xoá đã được cập nhật; không còn lỗi kiểu khi chạy `tsc`.",
            "Test liên quan xanh; đã chạy `/verify`.",
            "Nếu OpenAPI thiếu hoặc sai, đã ghi QUESTIONS.md thay vì tự sửa backend.",
            "Không thêm gói mới để sinh client; nếu cần, ghi QUESTIONS.md.",
        ],
        "example": """**Đúng** (dữ liệu giả):

Backend đổi `GET /items/{id}`: `price` thành chuỗi. Chạy lệnh sinh client, `tsc` báo 2 chỗ dùng `price` như số. Sửa 2 chỗ, thêm test định dạng giá, ghi trong báo cáo "Thay đổi API ảnh hưởng: GET /items/{id}, price đổi kiểu".

**Sai**: sửa tay tệp client sinh tự động cho hết lỗi kiểu, hoặc mở `backend/` sửa OpenAPI cho khớp. Lý do: lần sinh sau mất chỉnh sửa, và role frontend không được sửa backend.""",
        "pitfalls": [
            "Sửa tay tệp sinh tự động: sửa ở nguồn hoặc cách sinh, không sửa kết quả.",
            "Tin OpenAPI mà không xem có lỗi thời không: nếu nghi sai, ghi QUESTIONS.md.",
            "Quên xử lý trường hợp endpoint bị xoá: tìm mọi chỗ gọi bằng tìm kiếm, không chỉ dựa lỗi biên dịch.",
            "Bỏ qua test sau khi sinh: kiểu đúng chưa chắc hành vi đúng.",
        ],
    },
    # ------------------------------------------------------------------- mobile
    "new-screen": {
        "inputs": [
            "Yêu cầu màn hình: mục đích, dữ liệu hiển thị, hành động, các trạng thái (tải, lỗi, rỗng).",
            "Nền tảng (SwiftUI hoặc Compose) và một màn hình tương tự trong `mobile/` làm mẫu.",
            "Cách điều hướng và nguồn dữ liệu đang dùng trong app.",
            "Quy ước thiết kế/code của công ty: nếu repo chưa có skill ngữ cảnh tương ứng, nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Màn hình: <TênMànHình>

- Nền tảng: <iOS|Android|cả hai>
- Tệp: <view>, <view model>, <điều hướng>, <test>
- Trạng thái xử lý: <tải | lỗi | rỗng | có dữ liệu>
- Chuỗi chữ: <khoá string resource đã thêm>
- Điều hướng: <từ đâu tới, thoát về đâu>
- Quyền mới cần: <không | quyền gì, lý do>
- Test: <snapshot/UI test: tên>
- Đã chạy: <swiftlint|ktlint|gradlew lint> -> <kết quả>""",
        "checklist": [
            "View, view model và điều hướng tách riêng, giống màn hình mẫu.",
            "Không viết cứng chữ; mọi chuỗi dùng string resource.",
            "Có xử lý trạng thái tải, lỗi và rỗng.",
            "Có test (snapshot hoặc UI test) cho trạng thái chính, lỗi, rỗng.",
            "Mọi thay đổi nằm trong `mobile/**`; không đọc khoá ký hay thư mục `signing`.",
            "Không khai báo quyền mới nếu chưa cần; nếu cần thì ghi lý do để `store-checklist` đối chiếu.",
            "Lint của nền tảng xanh; đã chạy `/verify`.",
        ],
        "example": """**Đúng** (ví dụ minh hoạ, theo nền tảng của dự án):

~~~swift
struct OrderListView: View {
    @StateObject var model: OrderListViewModel
    var body: some View {
        switch model.state {
        case .loading: ProgressView()
        case .empty:   Text("orders_empty")        // khoá string resource
        case .error:   Text("orders_error")
        case .loaded(let rows): List(rows) { Text($0.title) }
        }
    }
}
~~~

**Sai**: view tự gọi mạng, viết cứng `Text("Chưa có đơn hàng")`, chỉ xử lý trạng thái có dữ liệu. Lý do: khó test, không dịch được và màn hình trắng khi lỗi/rỗng.""",
        "pitfalls": [
            "Gom logic mạng vào view: đưa vào view model để test được.",
            "Quên trạng thái rỗng/lỗi/mất mạng: màn hình trắng là lỗi hay gặp nhất.",
            "Viết cứng chữ hoặc kích thước: dùng string resource và đơn vị thích ứng.",
            "Vô tình giữ tham chiếu mạnh gây rò bộ nhớ (closure, observer): kiểm vòng đời khi huỷ màn hình.",
        ],
    },
    "release-build": {
        "inputs": [
            "Quy tắc đánh số version/build: theo skill `mobile-release-process` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md, chưa tự đoán quy tắc.",
            "Nhánh/commit cần build và nơi khai báo version trong `mobile/`.",
            "Lệnh build bản thử mà dự án dùng (trong số `fastlane beta`, `xcodebuild`, `./gradlew assemble`).",
            "Việc ký bản build do cấu hình sẵn của dự án/leader; role này không cần và không được đọc khoá ký.",
        ],
        "template": """## Build bản thử

- Nền tảng: <iOS|Android>
- Version trước -> sau: <x.y.z (n)> -> <x.y.z (n+1)>
- Tệp đã sửa: <tệp khai báo version>
- Lệnh build: <fastlane beta | xcodebuild ... | ./gradlew assemble...>
- Kết quả: <thành công|lỗi + tóm tắt>
- Sản phẩm: <đường dẫn/tên bản build nội bộ>
- Ghi chú cho QA: <thay đổi chính, việc cần kiểm>
- Chưa làm (việc của leader): phát hành lên store, dùng khoá ký chính thức""",
        "checklist": [
            "Version/build number tăng đúng quy tắc (hoặc đã ghi QUESTIONS.md nếu chưa có quy tắc).",
            "Chỉ sửa trong `mobile/**`.",
            "Đã build bằng lệnh nằm trong danh sách được phép.",
            "Không đọc, không in, không sao chép file khoá ký (`*.jks`, `*.keystore`, `*.p12`, `*.p8`, `*.mobileprovision`, `signing/`).",
            "Không chạy lệnh đẩy lên store (`fastlane deliver|supply|release|pilot`, `altool --upload`, `gradlew publish`).",
            "Ghi chú cho QA nêu rõ đây là bản thử, không phải bản chính thức.",
            "Lint/test chạy trước build đều xanh.",
        ],
        "example": """**Đúng** (dữ liệu giả):

~~~
Android: 1.4.0 (42) -> 1.4.0 (43)
Lệnh: ./gradlew assembleDebug
Kết quả: thành công
Ghi chú QA: sửa màn hình danh sách đơn; kiểm trạng thái rỗng và mất mạng.
Chưa làm: phát hành store (leader).
~~~

**Sai**: build xong chạy `fastlane deliver` để "tiện lên luôn store", hoặc mở thư mục `signing/` kiểm khoá. Lý do: phát hành và khoá ký không thuộc quyền role này; lệnh và đường dẫn đó bị chặn.""",
        "pitfalls": [
            "Quên tăng build number: kênh phân phối thử sẽ từ chối hoặc trùng bản.",
            "Build trên cây làm việc còn thay đổi chưa commit: bản build không truy được về mã nguồn.",
            "Gặp lỗi ký khi build thì tìm khoá để sửa: dừng lại, ghi QUESTIONS.md cho leader xử lý.",
            "Gọi bản thử là bản phát hành trong ghi chú: dễ gây nhầm lẫn cho QA.",
        ],
    },
    "store-checklist": {
        "inputs": [
            "Manifest/Info.plist hiện tại và danh sách tính năng thực tế của app (đọc từ `mobile/`).",
            "Tài liệu nội dung store nếu có trong repo: mô tả, ảnh chụp màn hình, chính sách dữ liệu, phân loại độ tuổi.",
            "Quy trình và yêu cầu phát hành của công ty: theo skill `mobile-release-process` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Checklist store: <app> <version>

| Mục | Đạt? | Bằng chứng/tệp | Việc cần làm |
|---|---|---|---|
| Quyền khớp tính năng | <đạt|thiếu|thừa> | <manifest/Info.plist> | <...> |
| Mô tả và từ khoá | <...> | <tệp> | <...> |
| Ảnh chụp màn hình | <...> | <tệp> | <...> |
| Chính sách dữ liệu | <...> | <tệp/liên kết> | <...> |
| Phân loại độ tuổi | <...> | <...> | <...> |

- Chỗ thiếu cần leader/chủ sản phẩm: <danh sách, đã ghi QUESTIONS.md>
- Không tự phát hành; việc phát hành do leader.""",
        "checklist": [
            "Mỗi quyền khai báo đều có tính năng dùng nó; không có quyền thừa.",
            "Mỗi tính năng cần quyền đều có khai báo và chuỗi giải thích lý do xin quyền.",
            "Có mô tả, ảnh chụp màn hình, chính sách dữ liệu cho cả hai store, hoặc đã nêu rõ mục nào thiếu.",
            "Phần khai báo dữ liệu thu thập khớp với những gì code thật sự thu thập.",
            "Mọi chỗ thiếu có trong QUESTIONS.md với người cần quyết.",
            "Chỉ đọc `mobile/**` và tài liệu; không đọc khoá ký, không chạy lệnh phát hành.",
        ],
        "example": """**Đúng** (dữ liệu giả):

| Mục | Đạt? | Bằng chứng | Việc cần làm |
|---|---|---|---|
| Quyền khớp tính năng | thừa | AndroidManifest: `READ_CONTACTS`, không có code dùng | bỏ quyền hoặc giải thích; hỏi leader |
| Chính sách dữ liệu | thiếu | không có tệp/liên kết | ghi QUESTIONS.md cho chủ sản phẩm |

**Sai**: ghi "Đạt hết" chỉ vì app build được, không đối chiếu manifest với code. Lý do: store có thể từ chối vì quyền thừa hoặc khai báo dữ liệu sai.""",
        "pitfalls": [
            "Chỉ nhìn manifest mà không dò code thực dùng quyền: đối chiếu cả hai chiều.",
            "Quên chuỗi giải thích lý do xin quyền (iOS bắt buộc).",
            "Tự soạn nội dung chính sách dữ liệu: đây là việc pháp lý, chỉ nêu chỗ thiếu và hỏi người phụ trách.",
            "Biến checklist thành lệnh phát hành: role này chỉ rà soát, không phát hành.",
        ],
    },
    # ----------------------------------------------------------------------- qa
    "write-tests": {
        "inputs": [
            "Module/hàm cần phủ test và hành vi mong đợi (từ mô tả, tài liệu, code hiện có).",
            "Cách chạy test của dự án (pytest hoặc vitest) và vị trí đặt test.",
            "Chiến lược và quy tắc dữ liệu: theo skill `test-strategy` và `test-data-rules` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Bổ sung test: <module>

| Nhóm | Trường hợp | Tên test |
|---|---|---|
| Thường | <...> | <test_...> |
| Biên | <rỗng | nhỏ nhất | lớn nhất | trùng> | <test_...> |
| Lỗi | <đầu vào sai | phụ thuộc hỏng> | <test_...> |

- Tệp test: <tests/...>
- Dữ liệu giả dùng: <mô tả, theo test-data-rules nếu đã điền>
- Kết quả chạy: <lệnh> -> <x xanh, y đỏ>
- Test đỏ do lỗi code chính: <không | tên test, mô tả lỗi; đã báo, không sửa code chính>""",
        "checklist": [
            "Chỉ tạo/sửa file test trong vùng cho phép (`tests/`, `e2e/`, `*.test.*`, `test_*.py`...).",
            "Có đủ ba nhóm: thường, biên, lỗi.",
            "Mỗi test độc lập, chạy riêng và chạy thứ tự khác vẫn đúng.",
            "Dữ liệu là dữ liệu giả; không gọi dịch vụ thật, không đọc `.env*`.",
            "Mỗi test kiểm một hành vi và có khẳng định cụ thể (không chỉ 'không lỗi').",
            "Đã chạy test và ghi kết quả; test đỏ vì code chính đã được báo cáo, không bị bỏ qua hoặc xoá.",
        ],
        "example": """**Đúng** (ví dụ minh hoạ, theo framework của dự án):

~~~python
def test_discount_zero_quantity_returns_zero():
    assert calc_discount(price=100, quantity=0) == 0

def test_discount_negative_price_raises():
    with pytest.raises(ValueError):
        calc_discount(price=-1, quantity=2)
~~~

**Sai**: `assert calc_discount(100, 2) is not None`, hoặc đánh dấu `skip` cho test đang đỏ. Lý do: khẳng định quá lỏng không bắt được lỗi, và skip che giấu lỗi thật.""",
        "pitfalls": [
            "Sửa code chính cho test xanh: role này chỉ ghi file test, hãy báo lỗi cho dev.",
            "Test phụ thuộc thứ tự hoặc dữ liệu từ test khác: tạo dữ liệu riêng cho từng test.",
            "Khẳng định lỏng hoặc sao chép logic code vào test: nêu kết quả mong đợi cụ thể.",
            "Làm test xanh bằng skip/xoá: giữ nguyên đỏ và báo cáo.",
            "Dùng dữ liệu thật hoặc gọi dịch vụ thật: chỉ dùng dữ liệu giả.",
        ],
    },
    "repro-bug": {
        "inputs": [
            "Báo cáo lỗi: bước tái hiện, kết quả thực tế, kết quả mong đợi, môi trường/phiên bản.",
            "Phần code liên quan để đọc (chỉ đọc).",
            "Dữ liệu giả để tái hiện: theo skill `test-data-rules` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Báo cáo lỗi: <tiêu đề ngắn>

- Tóm tắt: <một câu>
- Bước tái hiện: 1. <...> 2. <...> 3. <...>
- Kết quả thực tế: <...>
- Kết quả mong đợi: <...>
- Test tái hiện: <tests/...::tên_test>
- Lệnh chạy: <lệnh> -> đỏ, thông báo: <trích ngắn>
- Phạm vi nghi ngờ: <module/hàm, chỉ là giả thuyết>
- Chuyển cho: <dev/role phụ trách>; không sửa code chính""",
        "checklist": [
            "Test tái hiện đã chạy và đỏ.",
            "Test đỏ vì đúng lý do trong báo cáo, không phải vì lỗi cú pháp hay thiếu dữ liệu.",
            "Test nhỏ nhất có thể, một lỗi một test.",
            "Bước tái hiện, kết quả thực tế và mong đợi viết đủ, người khác làm theo được.",
            "Không sửa code chính, chỉ ghi file test; không đọc `.env*`.",
            "Dữ liệu trong báo cáo là dữ liệu giả, không dán secret hay dữ liệu cá nhân thật.",
        ],
        "example": """**Đúng** (dữ liệu giả):

~~~
Tóm tắt: tổng đơn sai khi áp mã giảm giá 100%
Test: tests/test_order.py::test_total_with_full_discount_is_zero
Thực tế: total = 5 (phí giữ lại). Mong đợi: 0.
Chạy: pytest tests/test_order.py -k full_discount -> đỏ (assert 5 == 0)
Chuyển cho: backend
~~~

**Sai**: mở code sửa luôn dòng tính phí cho test xanh, hoặc báo "đôi khi tổng sai" không kèm bước và test. Lý do: QA không được sửa code chính, và báo cáo mơ hồ không ai tái hiện được.""",
        "pitfalls": [
            "Test đỏ vì lý do khác (sai import, thiếu dữ liệu): đọc thông báo lỗi trước khi coi là tái hiện được.",
            "Gộp nhiều lỗi vào một test: tách để mỗi lỗi có bằng chứng riêng.",
            "Lỗi không ổn định: chạy nhiều lần, ghi tỉ lệ đỏ và điều kiện, đừng khẳng định chắc chắn.",
            "Không tái hiện được: ghi rõ đã thử gì và hỏi thêm thông tin, đừng suy đoán nguyên nhân.",
        ],
    },
    "e2e-scenario": {
        "inputs": [
            "User story và tiêu chí chấp nhận.",
            "Cách chạy ứng dụng ở môi trường test và địa chỉ truy cập (không dùng môi trường thật).",
            "Cấu hình Playwright hiện có trong `e2e/` và các kịch bản mẫu.",
            "Chiến lược và dữ liệu: theo skill `test-strategy` và `test-data-rules` nếu đã điền; chưa có thì nói rõ chưa có chuẩn và ghi QUESTIONS.md.",
        ],
        "template": """## Kịch bản e2e: <tên story>

Story: <Là <vai trò>, tôi muốn <việc> để <lợi ích>>

### Luồng chính
- Given <điều kiện, dữ liệu giả>
- When <hành động người dùng>
- Then <kết quả quan sát được>

### Luồng rẽ nhánh
- <tình huống: dữ liệu sai | mất quyền | rỗng> -> <kết quả mong đợi>

- Tệp: <e2e/...spec.ts>
- Dữ liệu: <dữ liệu giả, tạo và tự dọn sau mỗi kịch bản>
- Kết quả chạy: <npx playwright test ...> -> <x đạt, y lỗi>""",
        "checklist": [
            "Mỗi tiêu chí chấp nhận của story có ít nhất một kịch bản hoặc bước kiểm.",
            "Có luồng chính và ít nhất một luồng rẽ nhánh (lỗi, rỗng hoặc thiếu quyền).",
            "Mỗi kịch bản tự tạo dữ liệu giả và tự dọn, không phụ thuộc kịch bản khác.",
            "Dùng bộ chọn bền (vai trò, nhãn, `data-testid` đã có), không dùng vị trí hay lớp CSS dễ đổi.",
            "Chờ theo điều kiện (Playwright auto-wait), không dùng chờ cố định.",
            "Không dùng tài khoản/dữ liệu thật, không ghi mật khẩu hay token vào tệp.",
            "Đã chạy và ghi kết quả; chỉ ghi file trong `e2e/`.",
        ],
        "example": """**Đúng** (ví dụ minh hoạ, theo cấu hình của dự án):

~~~ts
test('thêm sản phẩm vào giỏ', async ({ page }) => {
  await page.goto('/items');
  await page.getByRole('button', { name: 'Thêm vào giỏ' }).first().click();
  await expect(page.getByText('Giỏ hàng (1)')).toBeVisible();
});
~~~

Có thêm kịch bản rẽ nhánh: hết hàng thì nút bị vô hiệu.

**Sai**: `await page.waitForTimeout(5000)` rồi bấm `div:nth-child(3) > .btn`, dùng tài khoản dùng chung. Lý do: chậm, dễ hỏng khi giao diện đổi và kịch bản làm bẩn dữ liệu của người khác.""",
        "pitfalls": [
            "Kịch bản quá dài kiểm nhiều việc: tách theo từng tiêu chí để biết lỗi ở đâu.",
            "Phụ thuộc kết quả của kịch bản trước: mỗi kịch bản tự dựng bối cảnh.",
            "Bộ chọn mong manh: ưu tiên vai trò/nhãn; thiếu thì ghi QUESTIONS.md đề nghị frontend thêm.",
            "Chạy vào môi trường thật: chỉ chạy ở môi trường test.",
            "Kịch bản chập chờn: tìm nguyên nhân thay vì tăng thời gian chờ.",
        ],
    },
}
