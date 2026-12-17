#!/usr/bin/env bash
# ============================================================================
# Render Clash Verge Rev preview harness pages with headless Chrome.
#
# Usage:
#   dev/preview/screenshot.sh                      # all pages, reference-match mode
#   dev/preview/screenshot.sh --pages home,proxies
#   dev/preview/screenshot.sh --theme .research/theme-new.css
#   dev/preview/screenshot.sh --out .research/dom/shots --native
#   dev/preview/screenshot.sh --scope 1            # force @scope-wrapped injection
#   dev/preview/screenshot.sh --titlebar custom    # render app .the_titlebar
#   dev/preview/screenshot.sh --port 8799          # force a specific HTTP port
#
# Modes:
#   match  (default)  CSS viewport 929x772 @ DPR 1.5 -> 1393x1158 PNG.
#                     This reproduces preview/*.png, which were captured from
#                     the Windows app at 150% DPI (the CSS viewport is 929x772).
#   native            CSS viewport 1393x1158 @ DPR 1.0 -> 1393x1158 PNG.
#
# The script serves the repo root with python3 http.server so theme.css (and
# ?theme=...) can be fetched exactly like the real app does. A free port is
# picked automatically unless --port is given. Chrome uses the workspace
# profile dir (.chrome-profile); /tmp is not persistent in this environment.
# ============================================================================
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

PAGES="home,proxies,profiles,settings,overlays"
OUT="$ROOT/.research/dom/shots"
THEME="theme.css"
MODE="match"
SCOPE=""
TITLEBAR="native"
EXTRA=""
CHROME="${CHROME:-google-chrome-stable}"
PORT="${PORT:-}"

while [ $# -gt 0 ]; do
  case "$1" in
    --pages) PAGES="$2"; shift 2 ;;
    --pages=*) PAGES="${1#*=}"; shift ;;
    --out) OUT="$2"; shift 2 ;;
    --out=*) OUT="${1#*=}"; shift ;;
    --theme) THEME="$2"; shift 2 ;;
    --theme=*) THEME="${1#*=}"; shift ;;
    --native) MODE="native"; shift ;;
    --match) MODE="match"; shift ;;
    --scope) SCOPE="$2"; shift 2 ;;
    --scope=*) SCOPE="${1#*=}"; shift ;;
    --titlebar) TITLEBAR="$2"; shift 2 ;;
    --titlebar=*) TITLEBAR="${1#*=}"; shift ;;
    --extra) EXTRA="$2"; shift 2 ;;
    --port) PORT="$2"; shift 2 ;;
    -h|--help) sed -n '2,26p' "$0"; exit 0 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"
PROFILE="$ROOT/.chrome-profile"
cleanup_profile=""
if [ -e "$PROFILE/SingletonLock" ]; then
  # another Chrome (e.g. a parallel teammate's run) owns the shared profile
  PROFILE="$ROOT/.chrome-profile-run-$$"
  cleanup_profile="$PROFILE"
fi
mkdir -p "$PROFILE"

if [ "$MODE" = "native" ]; then
  WIN_W=1393; WIN_H=1158; DPR=1
  FINAL_W=1393; FINAL_H=1158
else
  # 929x772 CSS at 1.5 DPR produces 1394x1158; cropped to 1393x1158 below
  WIN_W=929; WIN_H=772; DPR=1.5
  FINAL_W=1393; FINAL_H=1158
fi

if [ -z "$PORT" ]; then
  PORT="$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1]); s.close()')"
fi

SERVER_PID=""
cleanup() {
  if [ -n "$SERVER_PID" ]; then kill "$SERVER_PID" 2>/dev/null || true; fi
  if [ -n "$cleanup_profile" ]; then rm -rf "$cleanup_profile" 2>/dev/null || true; fi
}
trap cleanup EXIT INT TERM

python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$ROOT" >"$OUT/_server.log" 2>&1 &
SERVER_PID=$!
ready=""
for _ in $(seq 1 50); do
  if ! kill -0 "$SERVER_PID" 2>/dev/null; then break; fi
  if curl -fsS --max-time 1 "http://127.0.0.1:$PORT/dev/preview/index.html" -o /dev/null 2>/dev/null; then ready=1; break; fi
  sleep 0.12
done
if [ -z "$ready" ]; then
  echo "failed to start static server on port $PORT (see $OUT/_server.log)" >&2
  tail -5 "$OUT/_server.log" >&2 || true
  exit 1
fi
echo "server: http://127.0.0.1:$PORT (pid $SERVER_PID) | theme: $THEME | mode: $MODE"

IFS=',' read -ra PAGE_LIST <<< "$PAGES"
for raw in "${PAGE_LIST[@]}"; do
  page="$(echo "$raw" | xargs)"
  [ -z "$page" ] && continue
  url="http://127.0.0.1:$PORT/dev/preview/index.html?page=$page&theme=$THEME"
  [ -n "$SCOPE" ] && url="$url&scope=$SCOPE"
  [ -n "$TITLEBAR" ] && url="$url&titlebar=$TITLEBAR"
  [ -n "$EXTRA" ] && url="$url&$EXTRA"
  raw_png="$OUT/_raw_$page.png"
  out_png="$OUT/$page.png"
  "$CHROME" \
    --headless=new --no-sandbox --disable-dev-shm-usage \
    --user-data-dir="$PROFILE" \
    --hide-scrollbars \
    --force-device-scale-factor="$DPR" \
    --window-size="$WIN_W,$WIN_H" \
    --virtual-time-budget=5000 \
    --run-all-compositor-stages-before-draw \
    --disable-gpu \
    --screenshot="$raw_png" \
    "$url" >"$OUT/_chrome_$page.log" 2>&1 || {
      echo "FAILED $page (see $OUT/_chrome_$page.log)" >&2; tail -5 "$OUT/_chrome_$page.log" >&2; continue; }
  if [ "$MODE" = "match" ]; then
    python3 - "$raw_png" "$out_png" "$FINAL_W" "$FINAL_H" <<'PY'
import sys
from PIL import Image
src, dst, w, h = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
im = Image.open(src)
if im.size != (w, h):
    im = im.crop((0, 0, min(w, im.width), min(h, im.height)))
im.convert('RGB').save(dst, optimize=True)
PY
    rm -f "$raw_png"
  else
    mv -f "$raw_png" "$out_png"
  fi
  echo "rendered $page -> $out_png"
done

exit 0
