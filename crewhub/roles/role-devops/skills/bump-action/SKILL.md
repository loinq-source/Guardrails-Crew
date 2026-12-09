---
name: bump-action
description: Cập nhật GitHub Action lên bản mới, khoá theo commit SHA và ghi chú version. Dùng khi cần nâng action hoặc thêm action mới.
---

# bump-action

## Cần có trước khi bắt đầu

- Tên action cần nâng hoặc thêm (owner/repo) và file workflow đang dùng nó trong `.github/`.
- Tag/phiên bản đích (vd v4.2.0); nếu chưa rõ, tra release mới nhất bằng `gh api repos/<owner>/<repo>/releases/latest` (chỉ đọc).
- Nội dung skill `action-pinning-policy` (nếu đã điền).

## Các bước

1. Đọc `action-pinning-policy`.
2. Tra commit SHA của tag mới bằng `git ls-remote` hoặc `gh api` (chỉ đọc).
3. Ghi `uses: owner/repo@<sha> # vX.Y.Z`; hook `require-sha-pin` chặn mọi tham chiếu không phải SHA.
4. Đọc release notes tìm thay đổi phá vỡ; chạy `workflow-lint` (actionlint + zizmor).

## Mẫu đầu ra

```markdown
## Nâng action: <owner/repo>

- Workflow bị ảnh hưởng: <đường dẫn .github/workflows/...>
- Phiên bản cũ -> mới: <vX.Y.Z> -> <vA.B.C>
- Commit SHA đầy đủ (40 ký tự): <sha>
- Cách tra SHA: <lệnh đã dùng, vd git ls-remote https://github.com/<owner>/<repo> refs/tags/<tag>*>

### Dòng đã đổi
~~~yaml
- uses: <owner/repo>@<sha-40-ky-tu> # <vA.B.C>
~~~

### Thay đổi phá vỡ trong release notes
- <không có | mô tả + chỗ phải sửa>

### Kết quả kiểm
- actionlint: <đạt | lỗi ...>
- zizmor: <đạt | cảnh báo ...>

### Cần leader làm
- Chạy thử workflow trên nhánh và bấm merge (role này không tự chạy workflow).
```

## Kiểm trước khi xong

- [ ] Mọi dòng `uses:` vừa sửa có dạng `owner/repo@<40 ký tự hex>`, không phải tag hay nhánh.
- [ ] SHA lấy từ chính repo gốc của action (không từ fork), và là SHA của commit, không phải SHA của tag annotated.
- [ ] Mỗi dòng có comment `# vX.Y.Z` đúng với SHA.
- [ ] Đã đọc release notes giữa phiên bản cũ và mới, ghi rõ có/không thay đổi phá vỡ.
- [ ] actionlint và zizmor đã chạy, kết quả ghi trong báo cáo.
- [ ] Chỉ sửa trong `.github/**`; không chạy workflow, không commit/push.

## Ví dụ

**Đúng**
~~~yaml
- uses: example-org/example-action@0000000000000000000000000000000000000000 # v4.2.0
~~~
SHA đủ 40 ký tự, có comment version, kèm ghi chú đã đọc release notes v4.1 -> v4.2.

**Sai**
~~~yaml
- uses: example-org/example-action@v4
~~~
Tag có thể bị đẩy sang commit khác; `require-sha-pin` sẽ chặn. SHA rút gọn 7 ký tự cũng sai vì có thể trùng.

## Lỗi thường gặp

- Lấy SHA của tag annotated (object tag) thay vì commit: dùng `refs/tags/<tag>^{}` hoặc `gh api repos/<o>/<r>/commits/<tag> --jq .sha`.
- Quên cập nhật comment version nên SHA và comment lệch nhau; luôn sửa cả hai cùng lúc.
- Bỏ qua release notes: đọc mục breaking change và input bị đổi tên trước khi coi là xong.
- Cố chạy workflow để thử: không làm; đề xuất leader chạy.
- Chuẩn ghim của công ty chưa có: ghi rõ chưa có chuẩn và thêm câu hỏi vào QUESTIONS.md theo skill `action-pinning-policy` nếu đã điền.
