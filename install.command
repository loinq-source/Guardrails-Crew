#!/usr/bin/env bash
# Bấm đúp trên macOS: mở Terminal và chạy install.sh.
cd "$(dirname "$0")" && ./install.sh
status=$?
[ $status -ne 0 ] && { echo; read -r -p "Lỗi (mã $status). Nhấn Enter để đóng."; }
exit $status
