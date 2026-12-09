# Guardrails-Crew

Bộ công cụ giúp cả team dùng Claude Code an toàn. Mỗi người mở Claude Code theo **đúng vai trò** của mình (backend, QA, BA...) và AI chỉ được làm những việc thuộc vai trò đó. Việc nguy hiểm (đọc file bí mật, xoá hàng loạt, push thẳng lên `main`) bị chặn cho mọi người.

Gồm 14 vai trò: 8 vai trò viết code (backend, frontend, mobile, qa, devops, security, dba, lead) và 6 vai trò không viết code (ba, ux, da, doc, pm, cs).

Phiên bản hiện tại: **1.10.0** · [Lịch sử thay đổi](CHANGELOG.md)

---

## Bắt đầu: 4 bước

### Bước 1. Chuẩn bị

Máy macOS, Linux hoặc WSL2 đã có **Python 3.9+**, **git** và **Claude Code**. Các công cụ kiểm tra còn lại (gitleaks, ruff...) lệnh cài sẽ tự cài giúp. Danh sách đầy đủ: [Chuẩn bị](docs/install.md#bước-1-chuẩn-bị).

### Bước 2. Cài (cách dễ nhất, một lệnh)

Mở terminal, chạy:

```bash
rm -rf ~/.gc && git clone -q -b v1.10.0 --depth 1 https://github.com/loinq-source/Guardrails-Crew ~/.gc && ~/.gc/scripts/install --roles backend,frontend,qa
```

Đổi `backend,frontend,qa` thành các vai trò bạn cần. Lệnh sẽ hỏi bạn một câu:

| Chọn | Dùng khi |
| --- | --- |
| **1. Local** | Cả team dùng chung một dự án. Đứng trong thư mục dự án rồi chạy lệnh. |
| **2. Public** | Chỉ bạn dùng, ở mọi dự án. Đứng ở đâu cũng được. |

Không có terminal (chỉ dùng ứng dụng VS Code hoặc Claude desktop)? Xem [cách cài trong ứng dụng](docs/install.md#cách-2-cài-trong-ứng-dụng-không-cần-terminal).

> Lệnh cài hiện **điều khoản rủi ro** của chế độ toàn quyền cho `cc-auto`. Đọc kỹ rồi mới gõ `dong y`; không đồng ý thì cứ Enter, mọi thứ khác vẫn dùng bình thường. Xem [Điều khoản](docs/terms.md).

### Bước 3. Kiểm tra

Lệnh cài tự kiểm tra ở cuối. Muốn kiểm lại bất cứ lúc nào:

```bash
~/.gc/scripts/doctor --project .
```

Kết quả `PASS` là xong. `FAIL` thì xem [Sửa lỗi thường gặp](docs/troubleshooting.md).

### Bước 4. Dùng

Trong dự án đã cài, gõ lệnh theo vai trò của bạn:

```bash
cc-be     # Backend. Tương tự: cc-fe, cc-qa, cc-ba, cc-ux...
```

Bảng đầy đủ các lệnh: [Dùng hằng ngày](docs/usage.md). Gõ `command not found` thì xem [mục này](docs/usage.md#báo-command-not-found).

---

## Quản lý sau khi cài

| Bạn muốn | Đọc |
| --- | --- |
| Xem đang cài bản nào, có bản mới không, cập nhật | [Cập nhật](docs/update.md) |
| Gỡ cài đặt | [Gỡ cài đặt](docs/uninstall.md) |
| Sửa lỗi thường gặp | [Sửa lỗi](docs/troubleshooting.md) |

## Dành cho leader

| Bạn muốn | Đọc |
| --- | --- |
| Cài kiểu local cho team, bật bảo vệ cao (`--admin`), cài từng bước | [Cài đặt chi tiết](docs/install.md) |
| Chạy agent tự động, việc hằng ngày của leader | [Dùng hằng ngày](docs/usage.md#chạy-agent-tự-động) |
| Phòng ban và trưởng phòng (`cc-auto`) | [Phòng ban](docs/departments.md) |
| Biết AI bị chặn những gì | [AI bị chặn gì](docs/blocked.md) |
| Chỉnh cấu hình | [Cấu hình](docs/configuration.md) |
| Việc đang chờ leader quyết | [QUESTIONS-FOR-LEADER.md](docs/QUESTIONS-FOR-LEADER.md) |

## Tìm hiểu thêm

| Bạn muốn | Đọc |
| --- | --- |
| Xem một vai trò được làm gì | [Hướng dẫn vai trò](docs/role-guides/README.md) |
| Dùng trong ứng dụng (VS Code, desktop) bằng `/crew:...` | [Dùng trong ứng dụng](docs/app.md) |
| Sửa chính repo này | [Phát triển](docs/development.md) |

## Điều khoản và quyền riêng tư

Dùng Guardrails-Crew nghĩa là bạn đồng ý với [Điều khoản dịch vụ](docs/terms.md). Tool chạy hoàn toàn trên máy bạn và không thu thập dữ liệu: xem [Chính sách quyền riêng tư](docs/privacy.md). Phát hiện lỗ hổng bảo mật: xem [Báo lỗi bảo mật](SECURITY.md).
