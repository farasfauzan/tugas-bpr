#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

render () {
  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --no-sandbox \
    --virtual-time-budget=4000 --print-to-pdf="$1" \
    "file://$(pwd)/out/tugas.html" 2>/dev/null
}

# pass 1: cari nomor halaman tiap bab
node build/gen.mjs
render out/final_raw.pdf
python3 build/pagemap.py

# pass 2: tulis nomor halaman ke daftar isi
node build/gen.mjs
render out/final_raw.pdf
python3 build/pagemap.py

# cap: nomor halaman, bookmark, metadata
python3 build/finalize.py
pdfinfo Tugas-Bahasa-Rakitan-MIPS.pdf | grep -E "Pages|Page size|File size"
