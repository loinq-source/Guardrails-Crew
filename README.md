# Crew Hub

Ứng dụng web chạy cục bộ để điều phối một đội Claude Code theo phòng ban. Mỗi thành viên là một tiến trình
`claude` riêng, làm việc trong git worktree riêng, có hook, quyền (scope) và skill riêng theo vai trò.

```
python3 -m crewhub dev --project /đường/dẫn/repo      # mở http://localhost:8787
```

Phòng ban: `dev` (backend, frontend, mobile, qa, devops, security, dba), `product` (ba, ux, pm), `data` (da),
`support` (doc, cs). Mỗi phòng có thêm một leader.

## Luồng việc
Người dùng nhập yêu cầu → leader chia việc (`send_message`) → nhân viên làm thẳng trong thư mục dự án (hoặc worktree riêng nếu chạy `--worktree`) → `report`
(hệ thống tự commit) → leader đánh giá, `merge_member` gộp nhánh → leader báo lại người dùng. Nhân viên có thể nhắn
nhau trực tiếp. Mọi tin đi qua hub nên giao diện hiển thị trực tiếp và tua lại được.

## Trước khi vào, giọng nói và cài đặt đội
- **Chọn ngôn ngữ trước khi vào:** lần đầu mở trang có màn hình chào: chọn tiếng Việt, English hoặc 日本語, nhập tên để các thành viên gọi bạn,
  và xem kiểm tra sẵn sàng (Python, git, Claude Code, đăng nhập, repo có commit). Ngôn ngữ đổi chức danh, lời nói của
  AI và toàn bộ chữ trên giao diện. Thành viên không có tên riêng, chỉ hiện chức danh (Backend, Kiểm thử…) để biết ai làm gì. Chỉ đổi được trước lệnh đầu tiên; muốn đổi sau đó thì chạy đội mới. Bỏ qua màn hình chào bằng
  `crewhub dev --lang vi|en|ja [--manager TÊN]`.
- **Giọng nói:** nút "Giọng nói" đọc to câu mở đầu của mỗi tin bằng giọng có sẵn của trình duyệt, mỗi người một cao độ và tốc độ
  (nam/nữ theo hồ sơ nhân vật trong `monitor/personas.py`). Chất lượng và số giọng phụ thuộc hệ điều hành; tiếng Việt thường chỉ có một giọng nữ.
- **Cài đặt đội:** nút "Cài đặt đội" bật/tắt skill và công cụ web (WebSearch, WebFetch) cho từng thành viên. Lưu ở
  `<dự án>/.crewhub/team-settings.json`; hook `monitor.guard` chặn ngay lần gọi tiếp theo, kể cả với người đang làm.
- **Tab "Phiên Claude":** xem luồng lệnh, kết quả và suy nghĩ của từng thành viên, kèm lệnh `claude --resume` để mở phiên thật.
- **Điều phối thành viên (`coordinator`):** có mặt ở mọi phòng ban. Việc 1, phân bổ: trưởng nhóm tự xét đội có làm được yêu cầu không;
  nếu được thì nhờ coordinator đọc dự án và đề xuất ai làm gì, thứ tự, quyền ghi cần cấp, rồi gửi kế hoạch về trưởng nhóm để trưởng nhóm giao
  việc (coordinator không giao việc trực tiếp). Việc 2, hook: quản lý quyền ghi của người khác. Khi hook scope chặn ai
  đó ghi file, hệ thống báo ngay cho coordinator; họ chỉ ĐỀ XUẤT vùng ghi tối thiểu bằng `grant_access`. Quyền an toàn được hệ thống tự duyệt thay trưởng nhóm; quyền nguy hiểm (xoá file, token/mật khẩu, CI/hạ tầng, migration, mẫu rộng)
  thì trưởng nhóm phải hỏi ý bạn: hệ thống từ chối `approve_access` nếu chưa hỏi và bạn chưa trả lời (hoặc bạn bấm Đồng ý/Từ chối ngay trên khung chat).
  Quyền được cấp hết khi sang lần chạy mới, hiện trong chat và trong "Cài đặt đội" để bạn gỡ. Hook bảo vệ chung (file nhạy cảm, ngoài dự án, lệnh phá huỷ) không thể nới.
- **Yêu cầu mới phải đợi việc cũ:** nếu đội còn đang làm mà bạn gửi yêu cầu mới, yêu cầu vào hàng chờ, trưởng nhóm xác nhận với bạn
  và chỉ nhận yêu cầu mới khi cả đội xong việc cũ. Nút "Làm ngay" bỏ qua hàng chờ.
- `crewhub dev --restart`: dừng đội đang chạy cho dự án rồi mở đội mới. Chạy lại `crewhub dev` mà không có `--restart` chỉ mở lại trang của đội cũ (vẫn lời nhắc và vai trò cũ).
- `crewhub check [--project DIR]` liệt kê những gì máy còn thiếu.

## Yêu cầu
Python 3.9+, `git` (repo đã có ít nhất một commit), Claude Code (`claude`) đã đăng nhập. Không cần thư viện ngoài.

## Bố cục thư mục (cùng bố cục đội ccp)
```
monitor/               ứng dụng: server.py, chat.py (hub), team.py, member.py, ready.py, personas.py, prompts.py, memory.py, index.html
.claude/agents/        mỗi vai một file <vai>.md (mô tả, skill, vùng ghi, quyền, hook) và các subagent kiểm tra
.claude/skills/        skill dùng chung; mỗi vai chỉ nạp skill ghi trong file agent của mình
.claude/hooks/         hook chốt an toàn (guardlib.py, scope_guard.py, guard.py, secret_scan.py ...)
.claude/team.settings.json   hook và skill dùng chung cho cả đội
context/               quy tắc làm việc của đội     later/   thứ tạm cất
CLAUDE.md  SETUP.md  run-team.sh  tests/
```
- Mỗi thành viên là một tiến trình `claude` riêng; hệ thống dựng lúc chạy một plugin nhỏ chỉ liên kết skill của vai đó, và file settings riêng chứa quyền + hook (hook chung và hook của vai).
- Tiến trình chạy với `--setting-sources project`, nên cấu hình và hook cá nhân của người dùng không lẫn vào.
- Bộ nhớ đội: `<dự án>/.crewhub/memory/team-memory.md`, lần sau bảo "tiếp tục" leader nhớ lần trước làm gì (xem `context/memory-policy.md`).

## Giới hạn
Chưa có nút gộp nhánh leader vào nhánh chính (hiện người dùng tự merge nhánh `crew/<lần-chạy>/leader`); chưa hiện chi phí
trên giao diện; chế độ quyền mặc định `acceptEdits`, các lệnh ngoài danh sách cho phép của vai trò bị từ chối.
