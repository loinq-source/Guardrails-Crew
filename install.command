#!/usr/bin/env bash
# Bấm đúp trên macOS: mở Terminal và chạy run-team.sh.
cd "$(dirname "$0")" && ./run-team.sh
status=$?
[ $status -ne 0 ] && { echo; read -r -p "Lỗi (mã $status). Nhấn Enter để đóng."; }
exit $status
