---
name: new-screen
description: Tạo màn hình mới (Swift/SwiftUI hoặc Kotlin/Compose) theo mẫu của app kèm test giao diện cơ bản. Dùng khi thêm màn hình.
---

# new-screen

## Cần có trước khi bắt đầu

- Yêu cầu màn hình: mục đích, dữ liệu hiển thị, hành động, các trạng thái (tải, lỗi, rỗng).
- Nền tảng (SwiftUI hoặc Compose) và một màn hình tương tự trong `mobile/` làm mẫu.
- Cách điều hướng và nguồn dữ liệu đang dùng trong app.
- Quy ước thiết kế/code của công ty: nếu repo chưa có skill ngữ cảnh tương ứng, nói rõ chưa có chuẩn và ghi QUESTIONS.md.

## Các bước

1. Tìm màn hình tương tự trong `mobile/` làm mẫu.
2. Tách view, view model, điều hướng; dùng string resource, không viết cứng chữ.
3. Thêm test (snapshot hoặc UI test) cho trạng thái chính, lỗi, rỗng.
4. Chạy lint của nền tảng rồi `/verify`.

## Mẫu đầu ra

```markdown
## Màn hình: <TênMànHình>

- Nền tảng: <iOS|Android|cả hai>
- Tệp: <view>, <view model>, <điều hướng>, <test>
- Trạng thái xử lý: <tải | lỗi | rỗng | có dữ liệu>
- Chuỗi chữ: <khoá string resource đã thêm>
- Điều hướng: <từ đâu tới, thoát về đâu>
- Quyền mới cần: <không | quyền gì, lý do>
- Test: <snapshot/UI test: tên>
- Đã chạy: <swiftlint|ktlint|gradlew lint> -> <kết quả>
```

## Kiểm trước khi xong

- [ ] View, view model và điều hướng tách riêng, giống màn hình mẫu.
- [ ] Không viết cứng chữ; mọi chuỗi dùng string resource.
- [ ] Có xử lý trạng thái tải, lỗi và rỗng.
- [ ] Có test (snapshot hoặc UI test) cho trạng thái chính, lỗi, rỗng.
- [ ] Mọi thay đổi nằm trong `mobile/**`; không đọc khoá ký hay thư mục `signing`.
- [ ] Không khai báo quyền mới nếu chưa cần; nếu cần thì ghi lý do để `store-checklist` đối chiếu.
- [ ] Lint của nền tảng xanh; đã chạy `/verify`.

## Ví dụ

**Đúng** (ví dụ minh hoạ, theo nền tảng của dự án):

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

**Sai**: view tự gọi mạng, viết cứng `Text("Chưa có đơn hàng")`, chỉ xử lý trạng thái có dữ liệu. Lý do: khó test, không dịch được và màn hình trắng khi lỗi/rỗng.

## Lỗi thường gặp

- Gom logic mạng vào view: đưa vào view model để test được.
- Quên trạng thái rỗng/lỗi/mất mạng: màn hình trắng là lỗi hay gặp nhất.
- Viết cứng chữ hoặc kích thước: dùng string resource và đơn vị thích ứng.
- Vô tình giữ tham chiếu mạnh gây rò bộ nhớ (closure, observer): kiểm vòng đời khi huỷ màn hình.
