
import fitz, json

src = 'out/final_raw.pdf'
dst = 'Tugas-Bahasa-Rakitan-MIPS.pdf'
doc = fitz.open(src)
pm = json.load(open('build/pagemap.json'))

W, H = doc[0].rect.width, doc[0].rect.height
grey = (0.45, 0.51, 0.60)
dark = (0.12, 0.18, 0.25)

for i, page in enumerate(doc):
    if i == 0:
        continue
    y = H - 28
    page.insert_text((42, y), 'Tugas Bahasa Rakitan — MIPS', fontname='helv', fontsize=6.8, color=grey)
    page.insert_text((W - 42 - 44, y), 'MARS 4.5', fontname='helv', fontsize=6.8, color=grey)
    num = str(i + 1)
    page.insert_text((W/2 - 3.2*len(num), y), num, fontname='hebo', fontsize=8.2, color=dark)
    page.draw_line(fitz.Point(42, y - 8), fitz.Point(W - 42, y - 8), color=(0.88, 0.91, 0.95), width=0.5)

toc = [
 [1, 'Judul', 1],
 [1, 'Daftar Isi', 2],
 [1, '1. Pendahuluan & Dasar Teori', pm['sec1']],
 [2, '1.1 Tiga format instruksi', pm['sec1']],
 [1, '2. Program 1 — R-Type: Kalkulator Aritmetika & Logika', pm['sec2']],
 [1, '3. Program 2 — I-Type: Pengolahan Array & Percabangan', pm['sec3']],
 [1, '4. Program 3 — J-Type: Prosedur, jal, j, dan jr', pm['sec4']],
 [1, '5. Program 4 — Counter: Kombinasi R, I, dan J', pm['sec5']],
 [1, '6. Pembahasan & Kesimpulan', pm['sec6']],
 [1, 'A. Lampiran — Reproduksi Simulasi', pm['sec7']],
 [1, 'B. Referensi', pm['sec8']],
]
doc.set_toc(toc)
doc.set_metadata({
 'title': 'Tugas Bahasa Rakitan — Program R-Type, I-Type, J-Type, dan Counter Kombinasi (MIPS)',
 'author': 'Faras',
 'subject': 'Tugas Bahasa Rakitan / Arsitektur Komputer — simulasi MARS 4.5',
 'keywords': 'MIPS, assembly, R-type, I-type, J-type, counter, MARS',
 'creator': 'MARS 4.5 + Chrome print',
 'producer': 'PyMuPDF',
})
doc.save(dst, garbage=4, deflate=True)
print('saved', dst, 'pages', doc.page_count)
