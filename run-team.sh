#!/usr/bin/env bash
# Cài Crew Hub như một ứng dụng độc lập: chép ứng dụng vào ~/.local/share/crewhub và tạo lệnh `crewhub`.
# Không chạm vào ~/.claude hay bất kỳ dự án nào.
#   ./install.sh                cài (hoặc cập nhật), rồi hỏi dự án + phòng ban và mở giao diện web
#   ./install.sh --no-launch    chỉ cài
#   ./install.sh --uninstall    gỡ
#   curl -fsSL https://raw.githubusercontent.com/loinq-source/Guardrails-Crew/main/install.sh | bash
set -euo pipefail

REPO="${CREWHUB_REPO:-https://github.com/loinq-source/Guardrails-Crew.git}"
HOME_DIR="${CREWHUB_HOME:-$HOME/.local/share/crewhub}"
BIN_DIR="${CREWHUB_BIN:-$HOME/.local/bin}"
launch=1; uninstall=0
for a in "$@"; do case "$a" in
  --no-launch) launch=0 ;; --uninstall) uninstall=1 ;;
  *) echo "Không hiểu tuỳ chọn: $a" >&2; exit 2 ;; esac; done

if [ "$uninstall" = 1 ]; then
  rm -rf "$HOME_DIR"
  [ -f "$BIN_DIR/crewhub" ] && grep -q "crewhub-managed" "$BIN_DIR/crewhub" && rm -f "$BIN_DIR/crewhub"
  echo "Đã gỡ Crew Hub (worktree và nhánh crew/* trong các dự án vẫn còn, tự xoá bằng git nếu cần)."; exit 0
fi

need() { command -v "$1" >/dev/null 2>&1 || { echo "Thiếu '$1': $2" >&2; exit 1; }; }
need python3 "cài Python 3 (python.org hoặc brew install python)"
need git "cài git"
python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' || { echo "Cần Python 3.9 trở lên" >&2; exit 1; }
command -v claude >/dev/null 2>&1 || { echo "Chưa có Claude Code (lệnh 'claude'). Cài theo https://docs.claude.com/claude-code rồi chạy lại." >&2; exit 1; }

src=""
if [ -n "${BASH_SOURCE[0]:-}" ] && [ -d "$(dirname "${BASH_SOURCE[0]}")/monitor" ]; then
  src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi
if [ -z "$src" ]; then
  tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
  git clone -q --depth 1 "$REPO" "$tmp/src"; src="$tmp/src"
fi

mkdir -p "$HOME_DIR" "$BIN_DIR"
rm -rf "$HOME_DIR/app"; mkdir -p "$HOME_DIR/app"
cp -R "$src/monitor" "$HOME_DIR/app/monitor"
cp -R "$src/.claude" "$HOME_DIR/app/.claude"
rm -f "$HOME_DIR/app/.claude/launch.json" "$HOME_DIR/app/.claude/settings.local.json"
find "$HOME_DIR/app" -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true
[ -f "$src/VERSION" ] && cp "$src/VERSION" "$HOME_DIR/VERSION"

cat > "$BIN_DIR/crewhub" <<SH
#!/usr/bin/env bash
# crewhub-managed
export PYTHONPATH="$HOME_DIR/app\${PYTHONPATH:+:\$PYTHONPATH}"
exec python3 -m monitor "\$@"
SH
chmod +x "$BIN_DIR/crewhub"

echo "Đã cài Crew Hub $(cat "$HOME_DIR/VERSION" 2>/dev/null || true)"
echo "  lệnh:   $BIN_DIR/crewhub"
case ":$PATH:" in *":$BIN_DIR:"*) ;; *) echo "Lưu ý: $BIN_DIR chưa nằm trong PATH; thêm vào ~/.zshrc: export PATH=\"$BIN_DIR:\$PATH\"" ;; esac
echo "Lần sau dùng: cd <dự án git đã có commit> && crewhub dev"

[ "$launch" = 1 ] && [ -r /dev/tty ] || exit 0
proj=""
if [ "$(uname)" = Darwin ]; then
  proj="$(osascript -e 'POSIX path of (choose folder with prompt "Chọn thư mục dự án (git repo đã có commit)")' 2>/dev/null || true)"
fi
if [ -z "$proj" ]; then printf "Đường dẫn dự án git (Enter để bỏ qua): "; read -r proj </dev/tty || true; fi
[ -n "$proj" ] || { echo "Bỏ qua. Khi cần: cd <dự án> && crewhub dev"; exit 0; }
proj="${proj%/}"; proj="${proj/#\~/$HOME}"
printf "Phòng ban (dev, product, data, support) [dev]: "; read -r dept </dev/tty || true
exec "$BIN_DIR/crewhub" "${dept:-dev}" --project "$proj"
