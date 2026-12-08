# Guardrails-Crew

Bộ plugin Claude Code theo vai trò, kèm lớp bảo vệ chung. Mỗi thành viên mở Claude Code theo đúng vai trò của mình và chỉ có hook, skill, subagent, quyền của vai trò đó. Mọi thao tác chỉ có hai trạng thái, được phép hoặc bị cấm; không có bước "hỏi người dùng" vì agent chạy không người trực.

Gồm: lớp chung `plugins/common`, 14 role `plugins/role-<role>` (8 viết code, 6 không viết code), gói quản trị `managed/`, script `setup`, `install-managed`, `doctor`, `uninstall`.

## Bắt đầu nhanh

Leader, một lệnh duy nhất (clone đúng tag rồi cài và tự kiểm tra):

```bash
git clone --depth 1 --branch v1.1.0 https://github.com/loinq-source/Guardrails-Crew.git ~/.guardrails-crew && ~/.guardrails-crew/scripts/install --roles backend,frontend,qa --target /đường/dẫn/dự-án
```

Thêm `--admin` để cài luôn gói quản trị cho máy chạy agent, `--dry-run` để xem trước. Thành viên mở session: `cc-be`, `cc-qa`... (xem [dùng hằng ngày](docs/usage.md)).

## Tìm hiểu theo nhu cầu

| Bạn muốn | Đọc |
| --- | --- |
| Cài vào dự án, nâng cấp, gỡ | [docs/install.md](docs/install.md) |
| Mở session theo vai trò, chạy agent tự động, việc leader hằng ngày | [docs/usage.md](docs/usage.md) |
| Biết cái gì bị chặn | [docs/blocked.md](docs/blocked.md) |
| Quyền, hook, skill của từng role (14 role) | [docs/role-guides/](docs/role-guides/README.md) |
| Chỉnh cấu hình, biến môi trường | [docs/configuration.md](docs/configuration.md) |
| Gặp lỗi | [docs/troubleshooting.md](docs/troubleshooting.md) |
| Sửa chính repo này (build, test, quy ước) | [docs/development.md](docs/development.md) |
| Điểm kế hoạch chưa rõ, chờ leader quyết | [docs/QUESTIONS-FOR-LEADER.md](docs/QUESTIONS-FOR-LEADER.md) |
| Lịch sử thay đổi | [CHANGELOG.md](CHANGELOG.md) |
