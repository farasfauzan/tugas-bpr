
import json, re, html as htmlmod
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

TEXT_W = 14.0  # cm (21 - 4 - 3)

# ---------- low level ----------
def run_font(run, name='Times New Roman', size=12, bold=None, italic=None):
    run.font.name = name
    run.font.size = Pt(size)
    if bold is not None: run.bold = bold
    if italic is not None: run.italic = italic
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts'); rPr.append(rFonts)
    for a in ('w:ascii','w:hAnsi','w:cs','w:eastAsia'):
        rFonts.set(qn(a), name)

def add_rich(p, markup, size=12, mono_size=None, force_bold=False):
    """parse <b>, <i>, <span class='mono'>, &amp; etc into runs"""
    mono_size = mono_size or max(8.0, size-1.5)
    markup = re.sub(r'([RIJ])-[Tt]ype', lambda m: m.group(1) + '\u2011' + m.group(0)[2:], markup)
    tokens = re.split(r'(<[^>]+>)', markup)
    bold = False; italic = False; mono = False
    for tok in tokens:
        if tok.startswith('<'):
            if re.match(r'<b\b', tok): bold = True
            elif tok == '</b>': bold = False
            elif re.match(r'<i\b', tok): italic = True
            elif tok == '</i>': italic = False
            elif re.match(r'<span[^>]*mono', tok): mono = True
            elif tok == '</span>': mono = False
            elif tok in ('<br>', '<br/>', '</br>'): p.add_run().add_break()
            continue
        if not tok: continue
        text = htmlmod.unescape(tok)
        r = p.add_run(text)
        if mono:
            run_font(r, 'Courier New', mono_size, bold=(bold or force_bold), italic=italic)
        else:
            run_font(r, 'Times New Roman', size, bold=(bold or force_bold), italic=italic)

# ---------- paragraph factories ----------
def p_normal(doc, markup='', indent=True, jc='both', size=12, after=0, before=0, mono_size=None):
    p = doc.add_paragraph(style='Normal')
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(before); pf.space_after = Pt(after)
    pf.alignment = {'both': WD_ALIGN_PARAGRAPH.JUSTIFY, 'left': WD_ALIGN_PARAGRAPH.LEFT,
                    'center': WD_ALIGN_PARAGRAPH.CENTER}[jc]
    if indent: pf.first_line_indent = Cm(1.25)
    if markup: add_rich(p, markup, size=size, mono_size=mono_size)
    return p

def p_heading(doc, level, num, text, centered=False):
    p = doc.add_paragraph(style='Heading %d' % level)
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0 if level == 1 else (14 if level == 2 else 10))
    pf.space_after = Pt(12 if level == 1 else (6 if level == 2 else 4))
    if centered:
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run_font(p.add_run(text), 'Times New Roman', 12, bold=True)
    else:
        pf.left_indent = Cm(1.25); pf.first_line_indent = Cm(-1.25)
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run_font(p.add_run(num + '\t' + text), 'Times New Roman', 12, bold=True)
    return p

def p_list(doc, num, markup, size=12, jc='both'):
    p = doc.add_paragraph(style='List Paragraph')
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0); pf.space_after = Pt(0)
    pf.left_indent = Cm(1.25); pf.first_line_indent = Cm(-1.25)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if jc == 'both' else WD_ALIGN_PARAGRAPH.LEFT
    run_font(p.add_run('%s.\t' % num), 'Times New Roman', size, bold=True)
    add_rich(p, markup, size=size)
    return p

def p_caption(doc, text, before=2, after=10):
    p = doc.add_paragraph(style='Caption')
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.line_spacing = 1.0
    pf.space_before = Pt(before); pf.space_after = Pt(after)
    r = p.add_run(text); run_font(r, 'Times New Roman', 10, italic=True)
    return p

def p_image(doc, path, width_cm=14.0, caption=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.space_before = Pt(8); pf.space_after = Pt(2)
    pf.first_line_indent = Cm(0)
    pf.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))
    if caption:
        p_caption(doc, caption, before=2, after=10)
    return p

def p_source(doc, text):
    p = doc.add_paragraph(style='Normal')
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pf.line_spacing = 1.0
    pf.space_before = Pt(2); pf.space_after = Pt(10)
    r = p.add_run(text); run_font(r, 'Times New Roman', 10, italic=True)
    return p

# ---------- table helpers ----------
def _border(tbl, sz=4):
    tblPr = tbl._tbl.tblPr
    old = tblPr.find(qn('w:tblBorders'))
    if old is not None: tblPr.remove(old)
    b = OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        e = OxmlElement('w:%s' % edge)
        e.set(qn('w:val'),'single'); e.set(qn('w:sz'),str(sz))
        e.set(qn('w:space'),'0'); e.set(qn('w:color'),'000000')
        b.append(e)
    tblPr.append(b)

def _margins(tbl, left=0.10, right=0.10, top=0.04, bottom=0.04):
    tblPr = tbl._tbl.tblPr
    mar = OxmlElement('w:tblCellMar')
    for side, v in (('top',top),('left',left),('bottom',bottom),('right',right)):
        e = OxmlElement('w:%s' % side)
        e.set(qn('w:w'), str(int(v*567))); e.set(qn('w:type'),'dxa')
        mar.append(e)
    tblPr.append(mar)

def _fixed(tbl, widths):
    tblPr = tbl._tbl.tblPr
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'),'fixed'); tblPr.append(lay)
    tbl.autofit = False
    for i, w in enumerate(widths):
        for row in tbl.rows:
            row.cells[i].width = Cm(w)
        tbl.columns[i].width = Cm(w)

def _row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement('w:cantSplit'); trPr.append(e)

def _header_repeat(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement('w:tblHeader'); trPr.append(e)

def cell_text(cell, markup, size=10, bold=False, jc='left', mono=False, line=1.0):
    cell.text = ''
    p = cell.paragraphs[0]
    pf = p.paragraph_format
    pf.space_before = Pt(1); pf.space_after = Pt(1); pf.line_spacing = line
    pf.first_line_indent = Cm(0); pf.left_indent = Cm(0)
    pf.alignment = {'left': WD_ALIGN_PARAGRAPH.LEFT, 'center': WD_ALIGN_PARAGRAPH.CENTER,
                    'both': WD_ALIGN_PARAGRAPH.JUSTIFY}[jc]
    if mono:
        r = p.add_run(htmlmod.unescape(markup)); run_font(r, 'Courier New', size, bold=bold)
    else:
        add_rich(p, markup, size=size, mono_size=max(8.0, size-1.5), force_bold=bold)

def add_data_table(doc, headers, rows, widths, size=10, header_size=None, jc_body='left', caption=None):
    if caption:
        cap = p_caption(doc, caption, before=8, after=4)
        cap.paragraph_format.keep_with_next = True
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _border(tbl, 4); _margins(tbl); _fixed(tbl, widths)
    hdr = tbl.rows[0]
    _header_repeat(hdr); _row_cant_split(hdr)
    for i, h in enumerate(headers):
        cell_text(hdr.cells[i], h, size=header_size or size, bold=True, jc='left')
    for r in rows:
        row = tbl.add_row(); _row_cant_split(row)
        for i, v in enumerate(r):
            cell_text(row.cells[i], v, size=size, jc=jc_body)
    # tabel pendek: jaga agar tidak terbelah antar halaman
    if len(rows) <= 12:
        for row in tbl.rows[:-1]:
            for c in row.cells:
                for par in c.paragraphs:
                    par.paragraph_format.keep_with_next = True
    return tbl

def add_code_block(doc, lines, size=8.0, width=TEXT_W):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _border(tbl, 2); _margins(tbl, left=0.15, right=0.15, top=0.10, bottom=0.10)
    _fixed(tbl, [width])
    cell = tbl.rows[0].cells[0]
    cell.text = ''
    first = True
    for ln in lines:
        p = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        pf = p.paragraph_format
        pf.space_before = Pt(0); pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        pf.first_line_indent = Cm(0); pf.left_indent = Cm(0)
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.keep_together = True
        r = p.add_run(ln if ln else ' ')
        run_font(r, 'Courier New', size)
    return tbl
