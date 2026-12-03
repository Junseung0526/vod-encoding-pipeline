#!/bin/sh
# slides.html → 발표자료.pdf (Chrome 헤드리스)
cd "$(dirname "$0")"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu \
  --no-pdf-header-footer --virtual-time-budget=5000 \
  --print-to-pdf="$PWD/발표자료.pdf" "file://$PWD/slides.html" 2>/dev/null
echo "발표자료.pdf 갱신"
# 발표자 화면용 대본 (로컬 전용, git 제외): 대본.txt → notes.local.js
[ -f 대본.txt ] && python3 - <<'PY'
import json,re
notes={};cur=None
for l in open('대본.txt',encoding='utf-8'):
    m=re.match(r'^(\d\d) ',l)
    if m: cur=int(m.group(1)); notes[cur]=l; continue
    if l.startswith('────'): cur=None; continue
    if cur: notes[cur]+=l
open('notes.local.js','w',encoding='utf-8').write('window.NOTES='+json.dumps({k:v.strip() for k,v in notes.items()},ensure_ascii=False)+';')
PY
