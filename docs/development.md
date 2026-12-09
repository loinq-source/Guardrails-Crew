# Sửa chính repo này

Dành cho người chỉnh bộ plugin.

## Lệnh thường dùng

```bash
python3 scripts/dev/build-roles.py           # sinh lại plugin sau khi sửa dữ liệu vai trò
python3 scripts/dev/build-roles.py --check   # báo file sinh ra bị lệch (CI dùng)
python3 -m unittest discover -s tests        # chạy toàn bộ test
```

Khi chạy test cần các công cụ ở [Cài đặt](install.md#bước-1-chuẩn-bị) trong `PATH` (test dùng gitleaks thật).

## Cấu trúc

| Thư mục | Nội dung |
| --- | --- |
| `plugins/common/` | Lớp bảo vệ chung cho mọi vai trò |
| `plugins/role-<tên>/` | Plugin của từng vai trò (do `build-roles.py` sinh, **không sửa tay**) |
| `scripts/dev/roles_data.py`, `roles_data_nocode.py` | Dữ liệu 8 vai trò có code và 6 vai trò không code |
| `scripts/dev/skill_extras/` | Nội dung chi tiết của 42 skill tự viết |
| `scripts/dev/community_skills.py` | Skill cộng đồng nào đi vào vai trò nào |
| `vendor/community/` | Skill cộng đồng đã chép, khoá commit, có `PROVENANCE.md` |
| `plugins/_shared/hooks/lib/guardlib.py` | Thư viện hook gốc duy nhất, `build-roles.py` chép vào từng plugin |
| `plugins/crew/` | Lệnh `/crew:*` cho ứng dụng (do `build-roles.py` sinh từ `scripts/dev/crew_tool.py`, **không sửa tay**) |
| `managed/`, `templates/` | Gói quản trị và file mẫu cài vào dự án |
| `scripts/` | `install`, `update`, `setup`, `install-managed`, `doctor`, `uninstall` |

## Quy ước

- Mọi hook mới phải có test **chặn** và test **cho qua** trong `tests/`; lệnh trong `hooks.json` phải kết thúc bằng `|| exit 2`.
- Skill cộng đồng chỉ nạp bằng `scripts/dev/vendor-community.py` từ bản clone đã ghim commit, đọc lại nội dung, rồi mở Pull Request. Không cài thẳng bản mới nhất.
- Mọi GitHub Action và `rev` của pre-commit khoá theo commit SHA.
- Không đưa secret, token hay dữ liệu thật vào repo.
- Phát hành: gắn tag phiên bản mới (đừng di chuyển tag đã push), dự án luôn cài theo tag cụ thể.

[← Về README](../README.md)
