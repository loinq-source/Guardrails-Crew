# Phát triển repo này

Cho người sửa chính bộ plugin này.

```bash
python3 scripts/dev/build-roles.py           # sinh lại plugin từ scripts/dev/roles_data*.py
python3 scripts/dev/build-roles.py --check   # báo file sinh ra bị lệch (CI dùng)
python3 -m unittest discover -s tests        # toàn bộ test hook, setup, fail-closed
```

Cần các công cụ ở [Cài đặt](install.md#yêu-cầu) trong `PATH` khi chạy test (test dùng gitleaks thật). Quy ước:

- `plugins/_shared/hooks/lib/guardlib.py` là bản gốc duy nhất của thư viện hook; `build-roles.py` chép vào `hooks/lib/` của từng plugin.
- Dữ liệu role ở `scripts/dev/roles_data.py` (8 role có code) và `scripts/dev/roles_data_nocode.py` (6 role không code). Không sửa tay file sinh ra.
- Mọi hook mới phải có test chặn và test cho qua trong `tests/`, và lệnh trong `hooks.json` phải kết thúc bằng `|| exit 2`.
- Skill cộng đồng chép nguyên bản vào `plugins/role-*/skills/<tên>/` kèm `PROVENANCE.md` (khoá commit, mapping ở `scripts/dev/community_skills.py`); không cài thẳng bản mới nhất.
- Mọi GitHub Action và `rev` pre-commit khoá theo commit SHA; không đưa secret, token hay dữ liệu thật vào repo.
- Phát hành: gắn tag phiên bản, dự án luôn cài theo tag cụ thể.

[← Về README](../README.md)
