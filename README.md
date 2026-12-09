# Crew Hub

Ứng dụng web chạy cục bộ để điều phối một đội Claude Code theo phòng ban. Mỗi thành viên là một tiến trình
`claude` riêng, làm việc trong git worktree riêng, có hook, quyền (scope) và skill riêng theo vai trò.

```
python3 -m crewhub dev --project /đường/dẫn/repo      # mở http://localhost:8787
```

Phòng ban: `dev` (backend, frontend, mobile, qa, devops, security, dba), `product` (ba, ux, pm), `data` (da),
`support` (doc, cs). Mỗi phòng có thêm một leader.

## Luồng việc
Người dùng nhập yêu cầu → leader chia việc (`send_message`) → nhân viên làm trong worktree của mình → `report`
(hệ thống tự commit) → leader đánh giá, `merge_member` gộp nhánh → leader báo lại người dùng. Nhân viên có thể nhắn
nhau trực tiếp. Mọi tin đi qua hub nên giao diện hiển thị trực tiếp và tua lại được.

## Trước khi vào, giọng nói và cài đặt đội
- **Chọn ngôn ngữ trước khi vào:** lần đầu mở trang có màn hình chào: chọn tiếng Việt, English hoặc 日本語, nhập tên để các thành viên gọi bạn,
  và xem kiểm tra sẵn sàng (Python, git, Claude Code, đăng nhập, repo có commit). Ngôn ngữ đổi chức danh, lời nói của
  AI và toàn bộ chữ trên giao diện. Thành viên không có tên riêng, chỉ hiện chức danh (Backend, Kiểm thử…) để biết ai làm gì. Chỉ đổi được trước lệnh đầu tiên; muốn đổi sau đó thì chạy đội mới. Bỏ qua màn hình chào bằng
  `crewhub dev --lang vi|en|ja [--manager TÊN]`.
- **Giọng nói:** nút "Giọng nói" đọc to câu mở đầu của mỗi tin bằng giọng có sẵn của trình duyệt, mỗi người một cao độ và tốc độ
  (nam/nữ theo hồ sơ nhân vật trong `crewhub/personas.py`). Chất lượng và số giọng phụ thuộc hệ điều hành; tiếng Việt thường chỉ có một giọng nữ.
- **Cài đặt đội:** nút "Cài đặt đội" bật/tắt skill và công cụ web (WebSearch, WebFetch) cho từng thành viên. Lưu ở
  `<dự án>/.crewhub/team-settings.json`; hook `crewhub.guard` chặn ngay lần gọi tiếp theo, kể cả với người đang làm.
- **Tab "Phiên Claude":** xem luồng lệnh, kết quả và suy nghĩ của từng thành viên, kèm lệnh `claude --resume` để mở phiên thật.
- **Điều phối thành viên (`coordinator`):** thành viên có mặt ở mọi phòng ban, quản lý quyền ghi của người khác. Khi hook scope chặn ai
  đó ghi file, hệ thống báo ngay cho coordinator; họ cấp thêm vùng ghi tối thiểu bằng `grant_access` (có hiệu lực ngay, hết khi sang lần chạy
  mới, hiện trong chat và trong "Cài đặt đội" để bạn gỡ). Hook bảo vệ chung (file nhạy cảm, ngoài dự án, lệnh phá huỷ) không thể nới.
- **Yêu cầu mới phải đợi việc cũ:** nếu đội còn đang làm mà bạn gửi yêu cầu mới, yêu cầu vào hàng chờ, trưởng nhóm xác nhận với bạn
  và chỉ nhận yêu cầu mới khi cả đội xong việc cũ. Nút "Làm ngay" bỏ qua hàng chờ.
- `crewhub check [--project DIR]` liệt kê những gì máy còn thiếu.

## Yêu cầu
Python 3.9+, `git` (repo đã có ít nhất một commit), Claude Code (`claude`) đã đăng nhập. Không cần thư viện ngoài.

## Cách vai trò được cô lập
- `crewhub/roles/role-<vai-trò>/`: plugin của vai trò (hook chặn ghi ngoài vùng, hook chất lượng, skill, quyền).
- `crewhub/roles/leader/`: plugin của leader. `crewhub/roles/common/`: hook an toàn dùng chung (secret, SQL, file nhạy cảm).
- Tiến trình chạy với `--setting-sources project`, nên cấu hình và hook cá nhân của người dùng không lẫn vào.

## Giới hạn
Chưa có nút gộp nhánh leader vào nhánh chính (hiện người dùng tự merge nhánh `crew/<lần-chạy>/leader`); chưa hiện chi phí
trên giao diện; chế độ quyền mặc định `acceptEdits`, các lệnh ngoài danh sách cho phép của vai trò bị từ chối.
