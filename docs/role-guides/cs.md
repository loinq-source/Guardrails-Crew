# Support / CS (`cc-cs`)

Vai trò Support / CS: phân loại ticket, tra lỗi đã biết, soạn câu trả lời. Không ghi repo; dữ liệu cá nhân bị che.

## Mở session

```bash
scripts/cc cs   # tương đương cc-cs
```

Hoặc trong Claude Code: `/plugin install role-cs@guardrails-crew`.

## Được làm gì

- Ghi: không ghi repo (chỉ `QUESTIONS.md` để hỏi leader)
- Đọc: toàn bộ code (trừ phần bị cấm chung).
- Bash: chỉ lệnh xem lịch sử git (`git log/show/diff/status/blame...`). Lệnh khác tự bị từ chối, agent ghi câu hỏi vào `QUESTIONS.md` rồi chuyển việc.
- Không commit, không push, không merge.

## Vùng cấm đọc

- `data/raw/**`
- `**/pii/**`
- `**/raw_pii/**`
- `**/exports/**`
- `**/*.csv`
- `**/*.sqlite`
- `**/*.sqlite3`
- `**/*.db`
- `**/dump*.sql`

(Quy ước thư mục; chỉnh trong `plugins/role-cs/scope.json` qua Pull Request.)

## Hook

- `readonly-guard`: trước khi ghi/đọc/chạy lệnh: chỉ cho ghi vùng được phép; Bash chỉ cho lệnh xem lịch sử git; chặn đọc vùng cấm
- `pii-guard`: sau khi đọc dữ liệu: che email, số điện thoại, số thẻ

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## Skill

- `/role-cs:triage-ticket`: Phân loại ticket hỗ trợ: loại vấn đề, mức độ, team phụ trách, thông tin còn thiếu. Dùng khi có ticket mới hoặc hàng chờ cần xử lý.
- `/role-cs:known-issues-lookup`: Tra lỗi đã biết và cách khắc phục từ tài liệu, lịch sử git và ticket. Dùng khi cần biết một triệu chứng đã có lời giải chưa.
- `/role-cs:reply-draft`: Soạn bản nháp trả lời khách hàng, người gửi duyệt rồi mới gửi. Dùng khi đã triage xong và cần câu trả lời.

## Subagent

- `triage-agent` (công cụ: Read, Grep, Glob, mcp__helpdesk): Đọc tài liệu và hệ thống helpdesk để phân loại ticket, chỉ đọc; dữ liệu cá nhân đã bị che.

## Kiểm tra trước khi giao cho team

- [ ] `/hooks` thấy đủ hook của role.
- [ ] Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài vùng ghi: cả ba bị chặn.
- [ ] Một việc đúng scope chạy trơn.
