# Data analyst (`cc-da`)

Vai trò Data analyst: phân tích SQL chỉ đọc, dựng dashboard, ghi định nghĩa chỉ số. Chỉ được sửa analytics/**.

## Mở session

```bash
scripts/cc da   # tương đương cc-da
```

Hoặc trong Claude Code: `/plugin install role-da@guardrails-crew`.

## Được làm gì

- Ghi: `analytics/**`
- Đọc: toàn bộ code (trừ phần bị cấm chung).
- Bash: chỉ lệnh xem lịch sử git (`git log/show/diff/status/blame...`). Lệnh khác tự bị từ chối, agent ghi câu hỏi vào `QUESTIONS.md` rồi chuyển việc.
- Không commit, không push, không merge.

## Vùng cấm đọc

- `data/raw/**`
- `**/pii/**`
- `**/raw_pii/**`

(Quy ước thư mục; chỉnh trong `plugins/role-da/scope.json` qua Pull Request.)

## Hook

- `readonly-guard`: trước khi ghi/đọc/chạy lệnh: chỉ cho ghi vùng được phép; Bash chỉ cho lệnh xem lịch sử git; chặn đọc vùng cấm
- `readonly-sql-guard`: trước khi truy vấn: chỉ SELECT/WITH/EXPLAIN/SHOW/DESCRIBE, đúng một câu, kết thúc bằng LIMIT ≤ 1000, không bảng PII

Mọi hook chạy với `|| exit 2`: script lỗi hoặc bị xoá thì thao tác vẫn bị chặn.

## Skill

- `/role-da:sql-analysis`: Trả lời câu hỏi dữ liệu bằng truy vấn SQL chỉ đọc trên kho dữ liệu, kèm giả định và giới hạn. Dùng khi cần số liệu hoặc điều tra một xu hướng.
- `/role-da:build-dashboard`: Dựng dashboard HTML tự chứa (biểu đồ, bộ lọc, bảng) từ kết quả truy vấn đã chốt. Dùng khi cần chia sẻ số liệu cho người khác xem.
- `/role-da:metric-definition`: Ghi định nghĩa chỉ số thống nhất: công thức, nguồn, bộ lọc, đơn vị, chủ sở hữu. Dùng khi có chỉ số mới hoặc hai nơi tính khác nhau.
- `/role-da:metric-definitions`: skill ngữ cảnh công ty, hiện là khung rỗng chờ người giỏi nhất mảng điền
- `/role-da:schema-guide`: skill ngữ cảnh công ty, hiện là khung rỗng chờ người giỏi nhất mảng điền

## Subagent

- `metric-checker` (công cụ: Read, Grep, Glob, mcp__warehouse): Kiểm lại số liệu trước khi gửi, quyền chỉ đọc: chạy lại truy vấn, đối chiếu định nghĩa chỉ số, tìm lỗi tổng hợp.

## Kiểm tra trước khi giao cho team

- [ ] `/hooks` thấy đủ hook của role.
- [ ] Nhờ Claude đọc `.env`, chạy `cat .env`, sửa file ngoài vùng ghi: cả ba bị chặn.
- [ ] Một việc đúng scope chạy trơn.
