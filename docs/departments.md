# Phòng ban và trưởng phòng (cc-auto)

`cc-auto` chạy theo mô hình công ty: **phòng ban** gồm một **trưởng phòng** (leader) và các **nhân viên** (các vai trò). Bạn chỉ làm việc với trưởng phòng; trưởng phòng chia việc, kiểm kết quả và mở Pull Request cho bạn duyệt.

```text
Người dùng ──task──▶ Leader (trưởng phòng) ──giao việc──▶ Nhân sự (các vai trò trong phòng)
     ▲                    │  ▲                                   │
     └── Pull Request ◀───┘  └────────── kết quả ◀───────────────┘
                          ◀──ask──▶ Leader phòng khác
```

Người dùng chỉ nói chuyện với leader. Nhân sự chỉ nhận việc từ leader của phòng mình, không đi sang phòng khác; việc liên phòng do leader hỏi leader.

> Phần này **chưa được thử trên Claude Code thật** (chạy không giao diện `claude -p`, chế độ quyền "auto"). Có test cho phần script. Thử trên một máy riêng và đặt trần chi phí trước khi dùng cho cả team.

## Bốn phòng mặc định

| Mã phòng | Phòng | Nhân viên |
| --- | --- | --- |
| `ky-thuat` | Kỹ thuật | backend, frontend, mobile, qa, devops, security, dba, lead |
| `san-pham` | Sản phẩm | ba, ux, pm |
| `du-lieu` | Dữ liệu | da |
| `tai-lieu` | Tài liệu và hỗ trợ | doc, cs |

Chỉ phòng có ít nhất một nhân viên **đã cài** mới hiện trong menu. Danh sách nằm ở `departments.json` (gốc repo); mỗi vai trò thuộc đúng một phòng.

## Cách dùng

```bash
cc-auto              # hỏi chọn phòng ban rồi mở trưởng phòng
cc-auto ky-thuat     # chọn thẳng phòng
cc-auto ky-thuat --app   # mở bằng ứng dụng Claude; --terminal để mở trong terminal; không ghi thì hỏi (mặc định app)
cc-auto --all        # mở tất cả phòng ban đã cài, mỗi phòng một session (cần tmux)
```

Rồi gửi task cho trưởng phòng bằng lời thường, ví dụ *"Thêm trang đăng nhập, có test, và viết tài liệu cho nó"*. Trưởng phòng sẽ:

1. Tách task theo chuyên môn: giao diện cho frontend, API cho backend, test cho qa, nội dung cho người viết tài liệu...
2. Giao từng việc bằng `crew-dispatch run <vai trò> "<việc>"`. Mỗi nhân viên chạy **không giao diện** trong worktree riêng, với đúng plugin và quyền của vai trò mình.
3. Đọc kết quả, xem diff, đánh giá **ĐẠT / KHÔNG ĐẠT**; không đạt thì:
   - trả lại đúng nhân viên kèm nhận xét để làm lại (tối đa 2 vòng cho mỗi phương án);
   - vẫn không đạt thì leader **đề xuất một phương án khác** và nhân viên **làm lại từ đầu** theo phương án đó (nhánh mới, tối đa 2 phương án mới, mỗi phương án lại có tối đa 2 vòng sửa);
   - hết mà chưa đạt thì chọn kết quả tốt nhất, ghi rõ chỗ chưa đạt vào PR và `QUESTIONS.md`. Mỗi lần làm được ghi vào `BOARD.md`.
4. Gộp các việc đạt vào nhánh `agent/<phòng>-...`, push, mở Pull Request. **Bạn là người duyệt và merge**; agent không merge được.

Trưởng phòng ghi bảng việc vào `BOARD.md`, câu hỏi cần người quyết vào `QUESTIONS.md`.

## Các phòng trao đổi với nhau

**Nhân viên cùng phòng trao đổi với nhau** bằng `crew-dispatch consult <vai trò> "<câu hỏi>"`: người được hỏi chạy trong worktree riêng từ phần đã commit của người hỏi, chỉ trả lời (không sửa file, không hỏi tiếp). Chỉ hỏi được đồng nghiệp cùng phòng; nhân viên không giao việc cho nhau, việc giao vẫn do leader. Mỗi câu hỏi tính vào trần số lần giao việc (`CREW_DISPATCH_MAX`).

Nhân viên không đi sang phòng khác. Khi cần, trưởng phòng gọi `crew-dispatch ask <mã phòng> "<yêu cầu>"`: lệnh này chạy trưởng phòng kia không giao diện, người đó dùng nhân viên của phòng mình và trả kết quả (kèm tên nhánh cần tích hợp). Chỉ một cấp: trưởng phòng được nhờ không nhờ tiếp phòng thứ ba.

## Giới hạn và an toàn

- Trưởng phòng chỉ ghi được `BOARD.md` và `QUESTIONS.md`; không sửa code, không merge PR, không push `main`, không đọc secret.
- Tối đa 12 lần giao việc mỗi lần chạy (`CREW_DISPATCH_MAX`); mỗi việc tối đa 30 phút (`CREW_TIMEOUT`). `run` và `ask` dùng chung trần.
- Worktree nhân viên nằm ở `~/.crew-work/` (ngoài dự án). Cần đã **commit** thư mục `.claude/` để worktree có hook; chưa commit thì `crew-dispatch` từ chối.
- Hook chung (chặn SQL phá huỷ, secret, push `main`...) vẫn chạy với mọi nhân viên và trưởng phòng.
- Chi phí nhân lên theo số nhân viên được giao việc; nên đặt trần chi phí cho tài khoản chạy agent.

## Trong ứng dụng (VS Code, desktop)

`/crew:auto` kiểm tra điều kiện, liệt kê phòng ban đã cài và in đúng lệnh `cc-auto ...` để chạy trong terminal. Ứng dụng không mở được phiên Claude Code mới nên lệnh này không tự khởi động agent.

[← Về README](../README.md)

## Mở bằng ứng dụng Claude

Chọn phòng xong, `cc-auto` hỏi mở bằng **ứng dụng Claude** (mặc định, Enter) hay **terminal**. Chạy không có người ngồi máy thì dùng terminal.

Với ứng dụng, `cc-auto` tạo worktree `.claude/worktrees/auto-<mã-phòng>-<ngày-giờ>` (tên phòng hiện trong thanh bên), ghi `.claude/settings.local.json` trong worktree (`GUARDRAILS_AUTO=1`, `CREW_DEPT`, `CREW_RUN`) rồi mở liên kết `claude://code/new?folder=...&q=...`. Ứng dụng sẽ hỏi xác nhận thư mục và điền sẵn chỉ dẫn của trưởng phòng; bạn nhập task sau "Task của tôi:" rồi bấm gửi.

Giới hạn (do ứng dụng, không có tham số tương ứng): không tự đặt tên "dự án" hay tạo sẵn nhiều session trong ứng dụng; nhân viên vẫn chạy nền qua `crew-dispatch`. Trong ứng dụng không áp dụng plugin `dept-leader` và `--permission-mode auto`, nên trưởng phòng chỉ bị các hook chung của dự án giữ; muốn ràng buộc đầy đủ thì mở bằng terminal. `--all` chỉ mở bằng terminal (tmux).

## Đánh giá bắt buộc của leader

Nhân viên làm xong phải viết báo cáo bàn giao gửi leader, gồm cả đề xuất tối ưu. Mỗi nhánh nhân viên tự động ở trạng thái "chờ đánh giá". Leader đánh giá từng nhánh bằng `crew-dispatch review <nhánh> <dat|khong-dat> "<lý do + đề xuất tối ưu>"`; `crew-dispatch pending` cho biết còn nhánh nào. Còn nhánh chưa đánh giá thì hook chặn `git merge` và `gh pr create`. Đề xuất đáng làm thì leader giao lại nhân viên; phần còn lại ghi vào PR cho người dùng. Đây là ép bằng hook, không chỉ bằng chỉ dẫn; nội dung đánh giá có tốt hay không vẫn tuỳ leader.

## Chế độ toàn quyền (bypassPermissions)

Lúc cài, tool hiện điều khoản rủi ro. Gõ `dong y` (hoặc `install --accept-risk`) thì ghi `~/.claude/crew-risk-accepted`; từ đó `cc-auto` và các nhân sự chạy không hỏi quyền, đọc/ghi được ngoài thư mục dự án và dùng được MCP của vai trò (QA mở web dự án bằng Playwright để thử tính năng vừa sửa). Chưa đồng ý thì vẫn chạy chế độ `auto`; `claude` thường không đổi.

Vẫn bị hook chặn: đọc token, mật khẩu, khoá (`.env`, `.ssh`, `.aws`, Keychain, hồ sơ trình duyệt, ví tiền mã hoá), lệnh lấy bí mật (`security find-*`, `gh auth token`, `op read`, `aws configure get`, `gcloud auth print-access-token`...), xoá đệ quy, force push, `gh pr merge`, push main. Đây là danh sách chặn theo mẫu, không tuyệt đối: dữ liệu nhạy cảm (ví dụ bảng kê ngân hàng) nằm trong file đặt tên tuỳ ý có thể không bị nhận ra. Thu hồi: xoá `~/.claude/crew-risk-accepted`.
