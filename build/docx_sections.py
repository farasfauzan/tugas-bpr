
# -*- coding: utf-8 -*-
import json, re, html as htmlmod
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docxlib import (p_normal, p_heading, p_list, p_caption, p_source, p_image,
                     add_data_table, add_code_block, cell_text, run_font)

REGS = ['zero','at','v0','v1','a0','a1','a2','a3','t0','t1','t2','t3','t4','t5','t6','t7',
        's0','s1','s2','s3','s4','s5','s6','s7','t8','t9','k0','k1','gp','sp','fp','ra']
def rn(n): return '$' + REGS[n]

OPNAME = {2:'j',3:'jal',4:'beq',5:'bne',8:'addi',9:'addiu',10:'slti',11:'sltiu',12:'andi',
          13:'ori',15:'lui',35:'lw',36:'lb',40:'sb',43:'sw'}
FNNAME = {0x00:'sll',0x02:'srl',0x03:'sra',0x08:'jr',0x0c:'syscall',0x10:'mfhi',0x12:'mflo',
          0x18:'mult',0x19:'multu',0x1a:'div',0x1b:'divu',0x20:'add',0x21:'addu',0x22:'sub',
          0x23:'subu',0x24:'and',0x25:'or',0x26:'xor',0x27:'nor',0x2a:'slt',0x2b:'sltu'}
MEAN = {
 'add':'rd = rs + rt','addu':'rd = rs + rt (tanpa trap)','sub':'rd = rs - rt','subu':'rd = rs - rt (tanpa trap)',
 'and':'rd = rs AND rt','or':'rd = rs OR rt','xor':'rd = rs XOR rt','nor':'rd = NOT (rs OR rt)',
 'slt':'rd = (rs < rt) ? 1 : 0','sll':'rd = rt << shamt','srl':'rd = rt >> shamt (logis)',
 'sra':'rd = rt >> shamt (aritmetika)','mult':'HI:LO = rs x rt (64 bit)','multu':'HI:LO = rs x rt (unsigned)',
 'div':'LO = rs / rt, HI = rs mod rt','mflo':'rd = LO','mfhi':'rd = HI','jr':'PC = rs (kembali ke $ra)',
 'syscall':'layanan sistem sesuai $v0','addi':'rt = rs + immediate (bertanda)','addiu':'rt = rs + immediate',
 'slti':'rt = (rs < imm) ? 1 : 0','sltiu':'rt = (rs < imm) ? 1 : 0 (unsigned)','andi':'rt = rs AND imm',
 'ori':'rt = rs OR imm','lui':'rt = imm << 16','lw':'rt = mem[rs + offset]','sw':'mem[rs + offset] = rt',
 'lb':'rt = mem[rs + offset] (1 byte)','sb':'mem[rs + offset] = rt (1 byte)',
 'beq':'jika rs = rt, lompat ke PC+4+offsetx4','bne':'jika rs != rt, lompat ke PC+4+offsetx4',
 'j':'PC = (PC+4)[31:28] : targetx4','jal':'$ra = PC+4; PC = targetx4'}

def bits(n, w): return format(n, '0%db' % w)

def decode(hexstr, addr):
    w = int(hexstr, 16) & 0xFFFFFFFF
    op = w >> 26; rs = (w >> 21) & 31; rt = (w >> 16) & 31; rd = (w >> 11) & 31
    sh = (w >> 6) & 31; fn = w & 63; imm = w & 0xFFFF; tgt = w & 0x3FFFFFF
    pc4 = addr + 4
    if op == 0:
        name = FNNAME.get(fn, 'funct 0x%x' % fn); kind = 'R'
        if name in ('sll','srl','sra'): asm = '%s %s, %s, %d' % (name, rn(rd), rn(rt), sh)
        elif name in ('mult','multu'): asm = '%s %s, %s' % (name, rn(rs), rn(rt))
        elif name in ('mflo','mfhi'): asm = '%s %s' % (name, rn(rd))
        elif name == 'jr': asm = 'jr %s' % rn(rs)
        elif name == 'syscall': asm = 'syscall'
        else: asm = '%s %s, %s, %s' % (name, rn(rd), rn(rs), rn(rt))
        fields = [('opcode',bits(op,6),'0'),('rs',bits(rs,5),rn(rs)),('rt',bits(rt,5),rn(rt)),
                  ('rd',bits(rd,5),rn(rd)),('shamt',bits(sh,5),str(sh)),('funct',bits(fn,6),'0x%02x' % fn)]
    elif op in (2,3):
        name = OPNAME[op]; kind = 'J'
        taddr = (pc4 & 0xF0000000) | (tgt << 2)
        asm = '%s 0x%08x' % (name, taddr)
        fields = [('opcode',bits(op,6),str(op)),('target',bits(tgt,26),'0x%08x' % taddr)]
    else:
        name = OPNAME.get(op, 'opcode %d' % op); kind = 'I'
        sgn = imm - 65536 if imm > 32767 else imm
        if name in ('lw','sw','lb','sb'): asm = '%s %s, %d(%s)' % (name, rn(rt), sgn, rn(rs))
        elif name in ('beq','bne'): asm = '%s %s, %s, 0x%08x' % (name, rn(rs), rn(rt), (pc4 + sgn*4) & 0xFFFFFFFF)
        elif name == 'lui': asm = 'lui %s, 0x%x' % (rn(rt), imm)
        else: asm = '%s %s, %s, %d' % (name, rn(rt), rn(rs), sgn)
        fields = [('opcode',bits(op,6),'0x%x' % op),('rs',bits(rs,5),rn(rs)),
                  ('rt',bits(rt,5),rn(rt)),('immediate',bits(imm,16),'0x%04x' % imm)]
    return {'kind':kind,'name':name,'asm':asm,'fields':fields,'mean':MEAN.get(name,'')}

def strip_comment(line):
    h = line.find('#')
    return (line[:h] if h >= 0 else line).rstrip()

def clean_comment(line):
    s = re.sub(r'^\s*#\s?', '', line).strip()
    return s

def section_tujuan(doc, META, TAIL):
    p_heading(doc, 2, '1.1.', 'Tujuan')
    p_normal(doc, 'Tugas ini bertujuan agar mahasiswa mampu membedakan tiga format instruksi arsitektur MIPS melalui program yang benar-benar dijalankan pada simulator. Secara rinci, tujuan yang ingin dicapai adalah:')
    tujuan = [
     '<b>Membuat contoh program dengan instruksi R-type</b> serta menjelaskan arti setiap barisnya.',
     '<b>Membuat contoh program dengan instruksi I-type</b> serta menjelaskan arti setiap barisnya.',
     '<b>Membuat contoh program dengan instruksi J-type</b> serta menjelaskan arti setiap barisnya.',
     '<b>Membuat program counter (perhitungan)</b> yang menggabungkan instruksi R-type, I-type, dan J-type dalam satu alur program.',
    ]
    for i, x in enumerate(tujuan, 1): p_list(doc, i, x)
    p_normal(doc, 'Keempat program disimulasikan dengan <span class="mono">MARS 4.5</span> (MIPS Assembler and Runtime Simulator). Seluruh keluaran, isi register, dan kode mesin yang ditampilkan pada dokumen ini diambil langsung dari simulator, bukan hasil perkiraan.')

def section_alat(doc, META):
    p_heading(doc, 2, '1.2.', 'Alat dan Bahan')
    p_heading(doc, 3, '1.2.1.', 'MARS 4.5')
    p_normal(doc, 'MARS (MIPS Assembler and Runtime Simulator) merupakan perangkat lunak yang mampu menerjemahkan berkas bahasa rakitan MIPS menjadi kode mesin sekaligus menjalankannya langkah demi langkah. MARS menampilkan isi register, isi memori, kode mesin hasil <i>assembly</i>, serta keluaran program pada satu jendela, sehingga sangat membantu ketika mempelajari perilaku tiap instruksi.')
    p_normal(doc, 'Versi yang digunakan pada tugas ini adalah MARS 4.5. Setiap program dijalankan melalui antarmuka grafis (tombol <b>Assemble</b> dan <b>Run</b>) maupun melalui mode baris perintah untuk merekam keluaran dan isi register secara otomatis.')
    p_source(doc, '(Sumber: https://courses.missouristate.edu/KenVollmar/mars/)')
    p_image(doc, 'evidence/ss/mars_00.png', 14.0, 'Gambar 1.1 Tampilan antarmuka MARS 4.5')
    p_heading(doc, 3, '1.2.2.', 'Java Runtime')
    p_normal(doc, 'MARS merupakan aplikasi berbasis Java sehingga memerlukan <i>Java Runtime Environment</i>. Pada tugas ini digunakan OpenJDK 21 pada sistem macOS. Simulator dijalankan dengan perintah berikut.')
    add_code_block(doc, ['java -jar Mars4_5.jar', 'java -jar Mars4_5.jar nc ic t0 t1 t2 src/01_r_type.asm'])
    p_heading(doc, 3, '1.2.3.', 'Komputer Pengembangan')
    p_normal(doc, 'Komputer yang dipakai adalah perangkat macOS berbasis Apple Silicon. Selain menjalankan MARS, komputer ini dipakai untuk menulis berkas <span class="mono">.asm</span>, menyusun laporan, dan memeriksa hasil simulasi melalui mode baris perintah.')

def section_teori(doc, TH):
    p_heading(doc, 2, '1.3.', 'Dasar Teori')
    p_normal(doc, 'MIPS adalah arsitektur <i>load-store</i> 32 bit. Operasi aritmetika hanya bekerja antar-register, sedangkan akses memori dilakukan khusus oleh instruksi <span class="mono">lw</span> dan <span class="mono">sw</span>. Setiap instruksi berukuran tepat 32 bit, dan 6 bit teratas selalu menjadi <b>opcode</b> yang menentukan kelompok instruksi.')
    p_heading(doc, 3, '1.3.1.', 'Format Instruksi MIPS')
    p_normal(doc, 'Dari 6 bit opcode itulah lahir tiga format instruksi. Format menentukan bagaimana sisa 26 bit dibagi menjadi medan (field). Ketiga susunan medan tersebut dapat digambarkan sebagai berikut.')
    add_code_block(doc, [
     'R-type : opcode(6) | rs(5) | rt(5) | rd(5) | shamt(5) | funct(6)',
     'I-type : opcode(6) | rs(5) | rt(5) | immediate(16)',
     'J-type : opcode(6) | target address(26)',
    ])
    p_normal(doc, '<b>R-type</b> selalu beropcode <span class="mono">000000</span>. Karena opcode-nya sama, operasi dibedakan oleh medan <span class="mono">funct</span> 6 bit, misalnya <span class="mono">add</span> (0x20), <span class="mono">sub</span> (0x22), <span class="mono">and</span> (0x24), <span class="mono">or</span> (0x25), dan <span class="mono">slt</span> (0x2a). Seluruh operand berada di register sehingga R-type tidak menyediakan tempat untuk konstanta.')
    p_normal(doc, '<b>I-type</b> memakai opcode selain 0, 2, dan 3, serta menyediakan medan <span class="mono">immediate</span> 16 bit. Medan ini dapat berarti konstanta (sign-extended), offset alamat pada <span class="mono">lw</span> dan <span class="mono">sw</span>, atau offset relatif percabangan pada <span class="mono">beq</span> dan <span class="mono">bne</span>. Karena hanya 16 bit, jangkauan konstanta adalah -32.768 sampai +32.767, sedangkan jangkauan percabangan sekitar +-128 KB.')
    p_normal(doc, '<b>J-type</b> hanya terdiri atas dua instruksi, yaitu <span class="mono">j</span> (opcode 2) dan <span class="mono">jal</span> (opcode 3). Alamat tujuan disimpan sebagai nomor kata 26 bit, lalu digabung dengan 4 bit teratas PC+4 sehingga jangkauannya mencapai 256 MB dalam region yang sama dengan PC.')
    p_heading(doc, 3, '1.3.2.', 'Register dan Syscall')
    p_normal(doc, 'MIPS memiliki 32 register umum bernomor 0 sampai 31. Sebagian register memiliki peran khusus menurut konvensi pemanggilan, seperti ditunjukkan pada tabel berikut.')
    add_data_table(doc, ['Register','Nomor','Peran'], TH['registers'], [3.2, 2.2, 8.6], size=10,
                   caption='Tabel 1.3.1 Register MIPS dan perannya')
    p_normal(doc, 'Interaksi dengan pengguna dilakukan melalui <i>syscall</i>, yaitu instruksi khusus yang meminta layanan kepada simulator. Nomor layanan diletakkan pada <span class="mono">$v0</span>, sedangkan argumen diletakkan pada <span class="mono">$a0</span>. Empat layanan yang dipakai pada tugas ini adalah sebagai berikut.')
    add_data_table(doc, ['Kode','Layanan','Argumen','Efek'], TH['syscalls'], [1.5, 3.2, 3.6, 5.7], size=10,
                   caption='Tabel 1.3.2 Syscall MARS yang digunakan')
    p_heading(doc, 3, '1.3.3.', 'Menjalankan Program di MARS')
    p_normal(doc, 'Langkah menjalankan program pada MARS adalah sebagai berikut.')
    steps = [
     'Buka MARS, pilih <b>File - Open</b>, lalu pilih berkas <span class="mono">.asm</span> yang akan dijalankan.',
     'Tekan <b>F3</b> (Assemble). Pesan kesalahan, bila ada, muncul pada panel <i>Mars Messages</i> beserta nomor barisnya.',
     'Tekan <b>F5</b> (Run). Keluaran program tampil pada panel <i>Run I/O</i>, sedangkan isi register dapat dilihat pada tab <b>Registers</b>.',
     'Untuk memeriksa langkah demi langkah, gunakan <b>F10</b> (step) sambil mengamati perubahan register dan program counter.',
    ]
    for i, x in enumerate(steps, 1): p_list(doc, i, x)

def section_program(doc, p, secno, src_path, dump_path, ev_path):
    lab = '1.%d.' % secno
    h2 = p_heading(doc, 2, lab, p['title'])

    p_heading(doc, 3, lab + '1.', 'Tujuan Program')
    for t in p['purpose']: p_normal(doc, t)

    lines = open(src_path, encoding='utf-8').read().split('\n')
    numbered = ['%3d  %s' % (i+1, l) for i, l in enumerate(lines) if not (i == len(lines)-1 and l == '')]
    p_heading(doc, 3, lab + '2.', 'Kode Program')
    p_normal(doc, 'Berkas <span class="mono">%s</span> berisi kode berikut. Nomor di sebelah kiri adalah nomor baris yang dipakai pada tabel penjelasan.' % p['file'].split('/')[-1])
    add_code_block(doc, numbered, size=8.0)

    hrow = p_heading(doc, 3, lab + '3.', 'Penjelasan Tiap Baris')
    p_normal(doc, 'Tabel berikut menjelaskan maksud setiap baris program beserta jenis instruksinya. Huruf R, I, dan J menandai format instruksi, P untuk <i>pseudo-instruction</i> yang diterjemahkan assembler, S untuk <i>syscall</i>, D untuk direktif assembler, serta L untuk label.')
    rows = []
    for r in p['rows']:
        seg = lines[r['from']-1:r['to']]
        if r['type'] == 'C':
            parts = [clean_comment(s) for s in seg]
            parts = [x for x in parts if x and not re.match(r'^[=\-#]{4,}$', x)]
            shown = ' / '.join(parts)
            if len(shown) > 90: shown = shown[:90] + '...'
        else:
            shown = '\n'.join(strip_comment(s).strip() for s in seg if strip_comment(s).strip())
        label = str(r['from']) if r['from'] == r['to'] else '%d-%d' % (r['from'], r['to'])
        rows.append([label, shown, r['type'], r['text']])
    add_data_table(doc, ['Baris','Instruksi','Tipe','Penjelasan'], rows, [1.2, 4.9, 1.0, 6.9], size=9,
                   caption='Tabel 1.%d.%d Penjelasan tiap baris Program %s' % (secno, 1, p['num']))

    p_heading(doc, 3, lab + '4.', 'Analisis Encoding')
    p_normal(doc, p['encNote'])
    dump = [l.strip() for l in open(dump_path).read().strip().split('\n')]
    erows = []
    for e in p['enc']:
        hexs = dump[e['idx']-1]
        addr = 0x400000 + (e['idx']-1)*4
        d = decode(hexs, addr)
        fld = '<span class="mono">' + '  '.join('%s %s (%s)' % (n, b, v) for n, b, v in d['fields']) + '</span>'
        erows.append(['0x%08x<br><span class="mono">%s</span><br>(%s)' % (int(hexs,16), d['asm'], e['note']),
                      fld, '<b>%s</b><br>%s' % (d['name'], d['mean'])])
    add_data_table(doc, ['Kode Mesin','Susunan Medan (Bit)','Arti'], erows, [3.3, 7.3, 3.4], size=8,
                   caption='Tabel 1.%d.%d Encoding instruksi Program %s' % (secno, 2, p['num']))

    p_heading(doc, 3, lab + '5.', 'Hasil Simulasi')
    ev = open(ev_path, encoding='utf-8').read().split('\n')
    blank = next((i for i, l in enumerate(ev) if l.strip() == ''), len(ev))
    out = ev[:blank]
    while out and re.match(r'^\s*\d+\s*$', out[-1]): out.pop()
    rest = ev[blank+1:] if blank < len(ev) else []
    regs = []; mems = []
    for l in rest:
        s = l.strip()
        if not s: continue
        m = re.match(r'^(\$\w+)\s+(0x[0-9a-fA-F]+)$', s)
        if m: regs.append((m.group(1), m.group(2), int(m.group(2), 16))); continue
        if s.startswith('Mem['): mems.append(s)
    p_normal(doc, 'Program dijalankan pada MARS 4.5 dengan mode baris perintah. Berikut tangkapan layar jendela terminal yang menampilkan perintah, keluaran program, serta isi register pada akhir eksekusi.')
    p_image(doc, 'evidence/ss/run_%s.png' % p['codeFile'][:2], 14.0,
            'Gambar 1.%d Keluaran Program %s pada MARS 4.5' % (int(p['num']) + 1, p['num']))
    if regs:
        parts = ['<span class="mono">%s = %s (%d)</span>' % (n, v, d) for n, v, d in regs]
        p_normal(doc, 'Setelah program selesai, MARS melaporkan keadaan register sebagai berikut:&nbsp;' + ', '.join(parts) + '.')
    if mems:
        p_normal(doc, 'Isi memori pada segmen data juga tampak pada baris <span class="mono">Mem[...]</span> di dalam gambar di atas.')
    p_normal(doc, 'Jumlah instruksi MIPS yang dieksekusi adalah <b>%d</b> instruksi (diukur dengan opsi <span class="mono">ic</span> pada MARS).' % p['evidence']['ic'])

    p_heading(doc, 3, lab + '6.', 'Pembahasan')
    for i, (q, a) in enumerate(p['discussion'], 1):
        p_list(doc, i, '<b>%s</b> %s' % (q, a))

def section_kesimpulan(doc, TAIL):
    h = p_heading(doc, 2, '1.8.', 'Kesimpulan')
    p_normal(doc, TAIL['conclusion']['intro'])
    add_data_table(doc, ['Aspek','R-Type','I-Type','J-Type'], TAIL['conclusion']['table'], [3.3, 3.9, 3.6, 3.2], size=9.5,
                   caption='Tabel 1.8.1 Perbandingan format instruksi R, I, dan J')
    for h, t in TAIL['conclusion']['points']:
        p_normal(doc, '<b>%s.</b> %s' % (h, t))

def section_lampiran(doc, TAIL):
    p_heading(doc, 2, '1.9.', 'Lampiran: Perintah Simulasi')
    p_normal(doc, TAIL['appendix']['intro'])
    rows = [[r[0], r[1], r[2], r[3]] for r in TAIL['appendix']['rows']]
    add_data_table(doc, ['No','Berkas','Perintah','Instruksi'], rows, [1.0, 3.2, 8.0, 1.8], size=8.5,
                   caption='Tabel 1.9.1 Perintah simulasi dan jumlah instruksi')
    p_normal(doc, TAIL['appendix']['note'])

def section_pustaka(doc, TAIL):
    h = p_heading(doc, 2, '1.10.', 'Daftar Pustaka')
    for i, r in enumerate(TAIL['refs'], 1):
        p_list(doc, i, r, jc='left')
