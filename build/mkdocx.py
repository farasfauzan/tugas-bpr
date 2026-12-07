
# -*- coding: utf-8 -*-
import json, os, sys
sys.path.insert(0, 'build')
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docxlib import p_normal, p_heading, run_font
import docx_sections as S

A = json.load(open('build/content_a.json'))
B = json.load(open('build/content_b.json'))
META = A['content']['meta']; TH = A['content']['theory']
PROGS = A['programs'] + B['programs']; TAIL = B['tail']

doc = Document('template/tpl.docx')
body = doc.element.body
for child in list(body):
    if child.tag.endswith('}sectPr'): continue
    body.remove(child)
for rid, rel in list(doc.part.rels.items()):
    if rel.reltype.endswith('/image') or rel.reltype.endswith('/comments') \
       or rel.reltype.endswith('/commentsExtended') or rel.reltype.endswith('/people'):
        try: doc.part.drop_rel(rid)
        except Exception: pass

# ---- judul ----
import os
IDENT = json.load(open('build/identity.json')) if os.path.exists('build/identity.json') else {}
TITLE = IDENT.get('title', 'TUGAS 1\nBAHASA RAKITAN')
NAME = IDENT.get('name', META.get('name', ''))
NIM = IDENT.get('nim', '……………………………')
KELAS = IDENT.get('kelas', '……………………………')

t = doc.add_paragraph(style='Heading 1')
pf = t.paragraph_format
pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
pf.line_spacing = 1.5; pf.space_before = Pt(0); pf.space_after = Pt(0)
tl = TITLE.split('\n')
run_font(t.add_run(tl[0]), 'Times New Roman', 12, bold=True)
for extra in tl[1:]:
    t.add_run().add_break()
    run_font(t.add_run(extra), 'Times New Roman', 12, bold=True)

for line in ['Nama : ' + NAME, 'NIM : ' + NIM, 'Kelas : ' + KELAS]:
    p = doc.add_paragraph(style='Normal')
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0)
    run_font(p.add_run(line), 'Times New Roman', 12)

S.section_tujuan(doc, META, TAIL)
S.section_alat(doc, META)
S.section_teori(doc, TH)

for i, p in enumerate(PROGS):
    S.section_program(doc, p, 4 + i, p['file'],
                      'out/code_%s.txt' % p['codeFile'][:2], p['evidence']['file'])

S.section_kesimpulan(doc, TAIL)
S.section_lampiran(doc, TAIL)
S.section_pustaka(doc, TAIL)

# ---- spacing di sekitar tabel ----
from docx.oxml.ns import qn
from docx.shared import Pt as _Pt
kids = list(doc.element.body)
for i, ch in enumerate(kids):
    nxt = kids[i+1] if i+1 < len(kids) else None
    prev = kids[i-1] if i > 0 else None
    if ch.tag == qn('w:p'):
        from docx.text.paragraph import Paragraph
        par = Paragraph(ch, doc)
        if nxt is not None and nxt.tag == qn('w:tbl'):
            par.paragraph_format.space_after = _Pt(6)
        if prev is not None and prev.tag == qn('w:tbl'):
            par.paragraph_format.space_before = _Pt(8)

cp = doc.core_properties
cp.title = 'Tugas 1 — Bahasa Rakitan: Program R-Type, I-Type, J-Type, dan Counter Kombinasi'
cp.subject = 'Bahasa Rakitan / Arsitektur Komputer — simulasi MARS 4.5'
cp.author = 'Faras'
cp.last_modified_by = 'Faras'
cp.keywords = 'MIPS, assembly, R-type, I-type, J-type, MARS'
cp.comments = 'Dibuat dengan MARS 4.5 sebagai simulator'
cp.category = 'Tugas'

out = sys.argv[1] if len(sys.argv) > 1 else 'Tugas-Bahasa-Rakitan-MIPS.docx'
doc.save(out)
print('saved', out, os.path.getsize(out))
