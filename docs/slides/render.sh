#!/bin/sh
# slides.html → 발표자료.pdf (Chrome 헤드리스)
cd "$(dirname "$0")"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu \
  --no-pdf-header-footer --virtual-time-budget=5000 \
  --print-to-pdf="$PWD/발표자료.pdf" "file://$PWD/slides.html" 2>/dev/null
echo "발표자료.pdf 갱신"
