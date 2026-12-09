# Điều khoản dịch vụ

Cập nhật lần cuối: 2026-12-09 · Áp dụng cho Guardrails-Crew từ phiên bản 1.10.0.

Khi cài hoặc dùng Guardrails-Crew ("Tool"), bạn đồng ý với các điều khoản dưới đây. Không đồng ý thì không cài và không dùng.

## 1. Tool là gì

Tool là bộ script, hook, plugin và tài liệu giúp giới hạn việc Claude Code được làm theo vai trò. Tool chạy **trên máy của bạn**, không phải dịch vụ đám mây, và không có máy chủ nào của nhóm phát triển xử lý dữ liệu của bạn. Tool không phải là sản phẩm của Anthropic và không được Anthropic bảo chứng. Claude Code là phần mềm riêng, tuân theo điều khoản của Anthropic.

## 2. Giấy phép sử dụng

Bạn được dùng Tool cho công việc trong tổ chức của mình. Nội dung của các skill cộng đồng trong `vendor/community/` và các thành phần bên thứ ba giữ nguyên giấy phép gốc, ghi tại file `PROVENANCE.md` và `LICENSE.txt` đi kèm. Chưa có giấy phép riêng cho mã nguồn của Tool ngoài quyền dùng nêu trên; muốn sao chép, phân phối lại hoặc dùng ngoài tổ chức, hãy liên hệ người duy trì ([Issues](https://github.com/loinq-source/Guardrails-Crew/issues)).

## 3. Tool giảm rủi ro, không loại bỏ rủi ro

Tool chặn nhiều thao tác nguy hiểm bằng cách đoán theo mẫu (xem [AI bị chặn gì](blocked.md#giới-hạn-cần-biết)). Đây là **lớp bảo vệ bổ sung**, không phải bảo đảm tuyệt đối:

- Một số cách vòng có thể không bị nhận ra, ví dụ ghép chuỗi tên file trong mã, hoặc dữ liệu nhạy cảm nằm trong file đặt tên tuỳ ý.
- AI có thể sai. Mọi mã, lệnh và tài liệu do AI tạo ra phải được người có trách nhiệm xem lại, nhất là Pull Request trước khi merge.
- Bạn vẫn phải giữ secret thật của staging và prod ngoài máy làm việc, bật sandbox, quét secret, bảo vệ nhánh chính và duyệt thay đổi cấu hình qua Pull Request.

## 4. Chế độ toàn quyền (`bypassPermissions`)

Chế độ này **chỉ bật khi bạn gõ `dong y`** (hoặc dùng `--accept-risk`) lúc cài. Khi bật, `cc-auto` và các nhân sự chạy không hỏi quyền, đọc và ghi được ngoài thư mục dự án, và dùng được MCP của vai trò. Bạn hiểu và chấp nhận rằng:

- Hook chỉ chặn theo danh sách mẫu đã biết; không tuyệt đối.
- Bạn chịu trách nhiệm với mọi hành động của agent trong chế độ này, gồm cả chi phí API phát sinh và dữ liệu bị thay đổi.
- Chỉ nên dùng trên máy hoặc container dành riêng, bằng user không phải root, với tài khoản có quyền tối thiểu.
- Thu hồi bất cứ lúc nào bằng cách xoá `~/.claude/crew-risk-accepted`.

## 5. Trách nhiệm của bạn

- Tuân thủ pháp luật, chính sách bảo mật và hợp đồng của tổ chức khi dùng Tool.
- Không dùng Tool để vô hiệu hoá kiểm soát an ninh của người khác, truy cập trái phép hoặc gây hại.
- Không đưa secret, dữ liệu cá nhân hay dữ liệu thật của khách hàng vào repo hoặc vào prompt.
- Tự bảo quản tài khoản, token và khoá của mình; Tool không tạo và không đọc secret.
- Tự xem lại thay đổi của Tool (đặc biệt khi cập nhật) trước khi áp dụng cho cả team. Luôn cài theo **tag** đã duyệt.

## 6. Dịch vụ bên thứ ba

Tool dùng hoặc gọi tới các dịch vụ và phần mềm của bên khác: GitHub (tải bản phát hành, Pull Request), Claude Code và dịch vụ của Anthropic, Homebrew/pipx/apt (tự cài công cụ), và tuỳ chọn Slack (webhook thông báo). Việc dùng chúng tuân theo điều khoản và chính sách riêng của từng bên; nhóm phát triển Tool không kiểm soát và không chịu trách nhiệm về các dịch vụ đó.

## 7. Không bảo hành

Tool được cung cấp **"nguyên trạng" và "như hiện có"**, không có bảo hành nào, rõ ràng hay ngầm định, gồm cả về tính phù hợp cho mục đích cụ thể, độ chính xác và không có lỗi. Các phần ghi "chưa thử trên Claude Code thật" trong tài liệu là chưa kiểm chứng; hãy thử trên máy riêng trước khi triển khai rộng. Tên khoá cấu hình của Claude Code có thể đổi giữa các phiên bản và làm Tool ngừng hoạt động đúng.

## 8. Giới hạn trách nhiệm

Trong phạm vi pháp luật cho phép, nhóm phát triển và người đóng góp không chịu trách nhiệm với thiệt hại gián tiếp, mất dữ liệu, mất lợi nhuận, gián đoạn công việc, lộ thông tin hay chi phí phát sinh do dùng hoặc không dùng được Tool, kể cả khi đã được báo trước khả năng đó. Điều này không loại trừ trách nhiệm mà pháp luật không cho phép loại trừ.

## 9. Hỗ trợ và thay đổi phiên bản

Hỗ trợ theo khả năng, qua [Issues](https://github.com/loinq-source/Guardrails-Crew/issues). Không cam kết thời gian phản hồi. Tool có thể thay đổi, ngừng một tính năng hay ngừng phát hành; thay đổi được ghi trong [CHANGELOG](../CHANGELOG.md). Bản đã cài vẫn dùng được; bạn tự quyết định có cập nhật hay không.

## 10. Thay đổi điều khoản

Điều khoản có thể được cập nhật trong các bản phát hành sau; ngày ở đầu trang là ngày sửa gần nhất. Tiếp tục dùng bản mới nghĩa là bạn chấp nhận điều khoản mới.

## 11. Liên hệ

Câu hỏi về điều khoản hoặc quyền riêng tư: mở một [Issue](https://github.com/loinq-source/Guardrails-Crew/issues). Lỗ hổng bảo mật: xem [SECURITY.md](../SECURITY.md), đừng đăng công khai.

Xem thêm: [Chính sách quyền riêng tư](privacy.md).

[← Về README](../README.md)
