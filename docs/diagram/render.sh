#!/bin/sh
# gen.py로 .drawio를 다시 만들고, 헤드리스 크롬으로 architecture.png를 뽑는다 (macOS, 크롬 필요)
set -e
cd "$(dirname "$0")"
URL=$(python3 gen.py)
TMP=$(mktemp -d)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
  --user-data-dir="$TMP/prof" --window-size=1800,1100 --force-device-scale-factor=2 \
  --virtual-time-budget=15000 --screenshot="$TMP/shot.png" "$URL" >/dev/null 2>&1
# 여백 자르기 (레이아웃 크기를 바꾸면 이 숫자도 조정)
sips -s format png --cropToHeightWidth 2050 3260 --cropOffset 30 150 "$TMP/shot.png" --out architecture.png >/dev/null
rm -rf "$TMP"
echo "architecture.png 갱신"
