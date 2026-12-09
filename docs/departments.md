# Phòng ban và trưởng phòng (cc-auto)

`cc-auto` chạy theo mô hình công ty: **phòng ban** gồm một **trưởng phòng** (leader) và các **nhân viên** (các vai trò). Bạn chỉ làm việc với trưởng phòng; trưởng phòng chia việc, kiểm kết quả và mở Pull Request cho bạn duyệt.

```text
Người dùng ──task──▶ Session leader ──Agent──▶ Nhân sự (sub-agent trong bản đồ agent của session đó)
     ▲                    │  ▲                         │  ▲
     └── Pull Request ◀───┘  └──── báo cáo + đề xuất ◀─┘  └─ SendMessage ─▶ đồng nghiệp cùng phòng
                          ◀──ask──▶ Leader phòng khác (session riêng)
```

Mỗi phòng chỉ có **một session leader**; nhân sự là các **sub-agent nằm trong bản đồ agent (Agent map)** của session đó, không mở session riêng. Người dùng chỉ nói chuyện với leader; leader nhận task, điều phối nhân sự, đánh giá rồi gửi kết quả. Nhân sự chỉ nhận việc từ leader của phòng mình; việc liên phòng do leader hỏi leader.

> Phần này **chưa được thử trên Claude Code thật** (sub-agent trong session, chế độ quyền "auto" hoặc toàn quyền). Có test cho phần script và hook. Thử trên một máy riêng và đặt trần chi phí trước khi dùng cho cả team.

## Bốn phòng mặc định

| Mã phòng | Phòng | Nhân viên |
| --- | --- | --- |
| `dev` | Kỹ thuật | backend, frontend, mobile, qa, devops, security, dba, lead |
| `product` | Sản phẩm | ba, ux, pm |
| `data` | Dữ liệu | da |
| `support` | Tài liệu và hỗ trợ | doc, cs |

Cài một phòng bằng `scripts/install --dept <mã-phòng>` (hoặc `/crew:install <mã-phòng>` trong ứng dụng): có sẵn **mọi nhân viên** của phòng đó, không chọn từng vai trò và không có lệnh riêng cho từng vai trò (không còn `cc-be`, `cc-qa`...). Chỉ phòng đã cài mới hiện trong menu; cài thêm phòng khác thì chạy lại với mã khác. Danh sách nằm ở `departments.json` (gốc repo); mỗi vai trò thuộc đúng một phòng.

## Cách dùng

```bash
cc-auto              # hỏi chọn phòng ban rồi mở trưởng phòng
cc-auto dev     # chọn thẳng phòng
cc-auto dev --app   # mở bằng ứng dụng Claude; --terminal để mở trong terminal; không ghi thì hỏi (mặc định app)
cc-auto --all        # mở tất cả phòng ban đã cài, mỗi phòng một session (cần tmux)
```

Rồi gửi task cho trưởng phòng bằng lời thường, ví dụ *"Thêm trang đăng nhập, có test, và viết tài liệu cho nó"*. Trưởng phòng sẽ:

1. Tách task theo chuyên môn: giao diện cho frontend, API cho backend, test cho qa, nội dung cho người viết tài liệu...
2. Giao từng việc bằng công cụ **Agent** (việc độc lập giao song song). Mỗi nhân sự là một sub-agent hiện trong Agent map, ràng buộc theo **đúng quyền vai trò** của mình (hook đọc `agent_type`), làm trong cùng worktree của leader.
3. Nhân sự làm xong gửi **báo cáo bàn giao kèm đề xuất tối ưu** cho leader. Leader đánh giá **ĐẠT / KHÔNG ĐẠT** bằng `crew-dispatch review`; không đạt thì:
   - giao lại đúng nhân sự kèm nhận xét để làm lại (tối đa 2 vòng cho mỗi phương án);
   - vẫn không đạt thì leader **đề xuất một phương án khác** và nhân sự **làm lại từ đầu** theo phương án đó (tối đa 2 phương án mới, mỗi phương án lại có tối đa 2 vòng sửa);
   - hết mà chưa đạt thì chọn kết quả tốt nhất, ghi rõ chỗ chưa đạt vào PR và `QUESTIONS.md`. Mỗi lần làm được ghi vào `BOARD.md`.
4. Mọi việc đã đánh giá thì leader tạo nhánh `agent/<phòng>-...`, commit, push, mở Pull Request. **Bạn là người duyệt và merge**; agent không merge được.

Trưởng phòng ghi bảng việc vào `BOARD.md`, câu hỏi cần người quyết vào `QUESTIONS.md`.

## Các phòng trao đổi với nhau

**Nhân sự cùng phòng trao đổi với nhau** bằng SendMessage (gọi theo tên vai trò do leader đặt): người được hỏi chỉ trả lời. Nhân sự không giao việc cho nhau và không tạo sub-agent lồng nhau (hook chặn); việc giao vẫn do leader.

Nhân viên không đi sang phòng khác. Khi cần, trưởng phòng gọi `crew-dispatch ask <mã phòng> "<yêu cầu>"`: lệnh này chạy trưởng phòng kia không giao diện (session riêng), người đó dùng sub-agent của phòng mình và trả kết quả (kèm tên nhánh cần tích hợp). Chỉ một cấp: trưởng phòng được nhờ không nhờ tiếp phòng thứ ba.

## Giới hạn và an toàn

- Trưởng phòng chỉ ghi được `BOARD.md` và `QUESTIONS.md`; không sửa code, không merge PR, không push `main`, không đọc secret.
- Tối đa 12 lần giao việc mỗi lần chạy (`CREW_DISPATCH_MAX`); mỗi lần nhờ phòng khác tối đa 30 phút (`CREW_TIMEOUT`). Việc giao nhân sự (hook `agent-gate`) và `ask` đều tính vào trần.
- Nhân sự làm trong worktree của session leader (terminal: `--worktree`; app: `.claude/worktrees/`), không đụng cây chính của bạn. `ask` chạy leader phòng khác ở `~/.crew-work/` và cần đã **commit** thư mục `.claude/`.
- Hook chung (chặn SQL phá huỷ, secret, push `main`...) vẫn chạy với mọi nhân viên và trưởng phòng.
- Chi phí nhân lên theo số nhân viên được giao việc; nên đặt trần chi phí cho tài khoản chạy agent.

## Trong ứng dụng (VS Code, desktop)

`/crew:auto` kiểm tra điều kiện, liệt kê phòng ban đã cài và in đúng lệnh `cc-auto ...` để chạy trong terminal. Ứng dụng không mở được phiên Claude Code mới nên lệnh này không tự khởi động agent.

[← Về README](../README.md)

## Mở bằng ứng dụng Claude

Chọn phòng xong, `cc-auto` hỏi mở bằng **ứng dụng Claude** (mặc định, Enter) hay **terminal**. Chạy không có người ngồi máy thì dùng terminal.

Với ứng dụng, `cc-auto` tạo worktree `.claude/worktrees/auto-<mã-phòng>-<ngày-giờ>` (tên phòng hiện trong thanh bên), ghi `.claude/settings.local.json` trong worktree (`GUARDRAILS_AUTO=1`, `CREW_DEPT`, `CREW_RUN`) rồi mở liên kết `claude://code/new?folder=...&q=...`. Ứng dụng sẽ hỏi xác nhận thư mục và điền sẵn chỉ dẫn của trưởng phòng; bạn nhập task sau "Task của tôi:" rồi bấm gửi.

Giới hạn (do ứng dụng, không có tham số tương ứng): không tự đặt tên "dự án" hay tạo sẵn nhiều session trong ứng dụng; nhân sự là sub-agent trong session đó. Bản app không nạp được plugin nên `cc-auto` ghi sẵn vào worktree: agent của các vai trò (`.claude/agents/`), hook (`scope-guard`, `agent-gate`, `review-gate`) trong `settings.local.json` và MCP của phòng (`.mcp.json`). Câu nhắc chỉ được điền sẵn, bạn phải bấm gửi. `--all` chỉ mở bằng terminal (tmux).

## Đánh giá bắt buộc của leader

Nhân viên làm xong phải viết báo cáo bàn giao gửi leader, gồm cả đề xuất tối ưu. Mỗi việc nhân sự làm xong (hook `agent-gate` thấy sub-agent kết thúc) tự động ở trạng thái "chờ đánh giá" kèm mã như `backend-1`. Leader đánh giá từng việc bằng `crew-dispatch review <mã> <dat|khong-dat> "<lý do + đề xuất tối ưu>"`; `crew-dispatch pending` cho biết còn việc nào. Còn việc chưa đánh giá thì hook chặn `git merge`, `gh pr create` và không cho leader dừng. Đề xuất đáng làm thì leader giao lại nhân viên; phần còn lại ghi vào PR cho người dùng. Đây là ép bằng hook, không chỉ bằng chỉ dẫn; nội dung đánh giá có tốt hay không vẫn tuỳ leader.

## Chế độ toàn quyền (bypassPermissions)

Lúc cài, tool hiện điều khoản rủi ro. Gõ `dong y` (hoặc `install --accept-risk`) thì ghi `~/.claude/crew-risk-accepted`; từ đó `cc-auto` và các nhân sự chạy không hỏi quyền, đọc/ghi được ngoài thư mục dự án và dùng được MCP của vai trò (QA mở web dự án bằng Playwright để thử tính năng vừa sửa). Chưa đồng ý thì vẫn chạy chế độ `auto`; `claude` thường không đổi.

Vẫn bị hook chặn: đọc token, mật khẩu, khoá (`.env`, `.ssh`, `.aws`, Keychain, hồ sơ trình duyệt, ví tiền mã hoá), lệnh lấy bí mật (`security find-*`, `gh auth token`, `op read`, `aws configure get`, `gcloud auth print-access-token`...), xoá đệ quy, force push, `gh pr merge`, push main. Đây là danh sách chặn theo mẫu, không tuyệt đối: dữ liệu nhạy cảm (ví dụ bảng kê ngân hàng) nằm trong file đặt tên tuỳ ý có thể không bị nhận ra. Thu hồi: xoá `~/.claude/crew-risk-accepted`.

## Quyền và MCP của nhân sự (sub-agent)

- **Quyền theo vai trò:** plugin của sub-agent không mang được hook riêng, nên hook của leader đọc `agent_type` rồi áp đúng `roles/<vai-trò>.json` (vùng được ghi, lệnh bị cấm). Leader (không có `agent_type`) vẫn chỉ ghi `BOARD.md`.
- **MCP:** `cc-auto` nạp gộp MCP của các vai trò trong phòng (QA có Playwright để thử web đang làm...) vào session leader; sub-agent dùng chung. Vì gộp chung nên MCP của vai trò này nhìn thấy được với vai trò khác trong phòng; giới hạn bằng chỉ dẫn và hook, không bằng cấu hình riêng.
- Chưa có hook chất lượng riêng từng vai trò khi nhân sự sửa file (ruff, pytest...) trong mô hình sub-agent; phần kiểm do leader giao cho nhân sự kiểm thử hoặc tự rà diff.
