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

## Yêu cầu
Python 3.9+, `git` (repo đã có ít nhất một commit), Claude Code (`claude`) đã đăng nhập. Không cần thư viện ngoài.

## Cách vai trò được cô lập
- `crewhub/roles/role-<vai-trò>/`: plugin của vai trò (hook chặn ghi ngoài vùng, hook chất lượng, skill, quyền).
- `crewhub/roles/leader/`: plugin của leader. `crewhub/roles/common/`: hook an toàn dùng chung (secret, SQL, file nhạy cảm).
- Tiến trình chạy với `--setting-sources project`, nên cấu hình và hook cá nhân của người dùng không lẫn vào.

## Giới hạn
Chưa có nút gộp nhánh leader vào nhánh chính (hiện người dùng tự merge nhánh `crew/<lần-chạy>/leader`); chưa hiện chi phí
trên giao diện; chế độ quyền mặc định `acceptEdits`, các lệnh ngoài danh sách cho phép của vai trò bị từ chối.
