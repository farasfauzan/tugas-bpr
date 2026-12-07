import fs from 'node:fs';
import path from 'node:path';

const ROOT = process.cwd();
const A = JSON.parse(fs.readFileSync(path.join(ROOT,'build/content_a.json'),'utf8'));
const B = JSON.parse(fs.readFileSync(path.join(ROOT,'build/content_b.json'),'utf8'));
const META = A.content.meta, TH = A.content.theory;
const PROGS = [...A.programs, ...B.programs];
const TAIL = B.tail;
let PAGEMAP = {};
try { PAGEMAP = JSON.parse(fs.readFileSync(path.join(ROOT,'build/pagemap.json'),'utf8')); } catch(e) { PAGEMAP = {}; }

const TYPES = {
  R:{short:'R', name:'R-type', cls:'t-r'},
  I:{short:'I', name:'I-type', cls:'t-i'},
  J:{short:'J', name:'J-type', cls:'t-j'},
  P:{short:'P', name:'pseudo', cls:'t-p'},
  S:{short:'S', name:'syscall', cls:'t-s'},
  D:{short:'D', name:'direktif', cls:'t-d'},
  L:{short:'L', name:'label', cls:'t-l'},
  C:{short:'C', name:'komentar', cls:'t-c'},
};

const REGS = ['zero','at','v0','v1','a0','a1','a2','a3','t0','t1','t2','t3','t4','t5','t6','t7','s0','s1','s2','s3','s4','s5','s6','s7','t8','t9','k0','k1','gp','sp','fp','ra'];
const rn = n => '$' + REGS[n];

const OPNAME = {2:'j',3:'jal',4:'beq',5:'bne',8:'addi',9:'addiu',10:'slti',11:'sltiu',12:'andi',13:'ori',15:'lui',35:'lw',36:'lb',40:'sb',43:'sw'};
const FNNAME = {0x00:'sll',0x02:'srl',0x03:'sra',0x08:'jr',0x0c:'syscall',0x10:'mfhi',0x12:'mflo',0x18:'mult',0x19:'multu',0x1a:'div',0x1b:'divu',0x20:'add',0x21:'addu',0x22:'sub',0x23:'subu',0x24:'and',0x25:'or',0x26:'xor',0x27:'nor',0x2a:'slt',0x2b:'sltu'};
const MEAN = {
  add:'rd = rs + rt', addu:'rd = rs + rt (tanpa overflow trap)', sub:'rd = rs − rt', subu:'rd = rs − rt (tanpa trap)',
  and:'rd = rs AND rt (bitwise)', or:'rd = rs OR rt', xor:'rd = rs XOR rt', nor:'rd = NOT (rs OR rt)',
  slt:'rd = (rs < rt) ? 1 : 0', sll:'rd = rt << shamt', srl:'rd = rt >> shamt (logis)', sra:'rd = rt >> shamt (aritmetika)',
  mult:'HI:LO = rs × rt (64 bit)', multu:'HI:LO = rs × rt (unsigned)', div:'LO = rs / rt, HI = rs mod rt',
  mflo:'rd = LO', mfhi:'rd = HI', jr:'PC = rs (kembali ke $ra)', syscall:'layanan sistem sesuai $v0',
  addi:'rt = rs + immediate (bertanda)', addiu:'rt = rs + immediate (tanpa trap)', slti:'rt = (rs < imm) ? 1 : 0',
  sltiu:'rt = (rs < imm) ? 1 : 0 (unsigned)', andi:'rt = rs AND zero-extended imm', ori:'rt = rs OR zero-extended imm',
  lui:'rt = imm << 16', lw:'rt = mem[rs + offset]', sw:'mem[rs + offset] = rt', lb:'rt = mem[rs + offset] (1 byte)',
  sb:'mem[rs + offset] = rt (1 byte)', beq:'jika rs = rt lompat ke PC+4+offset×4', bne:'jika rs ≠ rt lompat ke PC+4+offset×4',
  j:'PC = (PC+4)[31:28] : target×4', jal:'$ra = PC+4; PC = target×4',
};

function bin(n, w){ return n.toString(2).padStart(w,'0'); }

function decode(hex, idx){
  const addr = 0x400000 + (idx-1)*4;
  const pc4 = addr + 4;
  const w = parseInt(hex,16) >>> 0;
  const op = w >>> 26;
  const rs = (w>>>21)&31, rt=(w>>>16)&31, rd=(w>>>11)&31, sh=(w>>>6)&31, fn=w&63, imm=w&0xffff, tgt=w&0x3ffffff;
  let kind='I', name='', fields=[], asm='', mean='';
  if (op === 0){
    kind='R'; name = FNNAME[fn] || ('funct 0x'+fn.toString(16));
    if (name === 'sll' || name === 'srl' || name === 'sra') { asm = name+' '+rn(rd)+', '+rn(rt)+', '+sh; }
    else if (name === 'syscall') { asm = 'syscall'; }
    else if (name === 'jr') { asm = 'jr '+rn(rs); }
    else if (name === 'mult' || name === 'multu') { asm = name+' '+rn(rs)+', '+rn(rt); asm = 'mult ' + rn(rs)+', ' + rn(rt); }
    else if (name === 'mflo' || name === 'mfhi') { asm = name+' '+rn(rd); }
    else { asm = name+' '+rn(rd)+', '+rn(rs)+', '+rn(rt); }
    fields = [['opcode',bin(op,6),'0'],['rs',bin(rs,5),rn(rs)],['rt',bin(rt,5),rn(rt)],['rd',bin(rd,5),rn(rd)],['shamt',bin(sh,5),String(sh)],['funct',bin(fn,6),'0x'+fn.toString(16)]];
    mean = MEAN[name] || '';
  } else if (op === 2 || op === 3) {
    kind='J'; name = OPNAME[op];
    const jumpTarget = ((pc4 & 0xF0000000) | (tgt<<2)) >>> 0;
    asm = name + ' 0x' + jumpTarget.toString(16).padStart(8,'0');
    fields = [['opcode',bin(op,6),String(op)],['target',bin(tgt,26),'0x'+jumpTarget.toString(16).padStart(8,'0')]];
    mean = MEAN[name] || '';
  } else {
    kind='I'; name = OPNAME[op] || ('opcode '+op);
    if (name==='lw'||name==='sw'||name==='lb'||name==='sb') { asm = name+' '+rn(rt)+', '+imm+'('+rn(rs)+')'; }
    else if (name==='beq'||name==='bne') { const off = imm>32767?imm-65536:imm; const t2 = (pc4 + off*4) >>> 0; asm = name+' '+rn(rs)+', '+rn(rt)+', 0x'+t2.toString(16).padStart(8,'0'); }
    else if (name==='lui') { asm = 'lui '+rn(rt)+', 0x'+(imm).toString(16); }
    else { asm = name+' '+rn(rt)+', '+rn(rs)+', '+(imm>32767?imm-65536:imm); }
    fields = [['opcode',bin(op,6),'0x'+op.toString(16)],['rs',bin(rs,5),rn(rs)],['rt',bin(rt,5),rn(rt)],['immediate',bin(imm,16),'0x'+imm.toString(16)]];
    mean = MEAN[name] || '';
  }
  return {w, hex:'0x'+w.toString(16).padStart(8,'0'), kind, name, fields, asm, mean, op, imm, tgt};
}

const srcCache = {}, dumpCache = {}, evCache = {};
function src(p){ if(!srcCache[p.codeFile]) srcCache[p.codeFile] = fs.readFileSync(path.join(ROOT,p.file),'utf8').split('\n'); return srcCache[p.codeFile]; }
function dump(p){ const k=p.codeFile.slice(0,2); if(!dumpCache[k]) dumpCache[k]=fs.readFileSync(path.join(ROOT,'out/code_'+k+'.txt'),'utf8').trim().split('\n').map(s=>s.trim()); return dumpCache[k]; }
function evidence(p){ if(!evCache[p.codeFile]) evCache[p.codeFile]=fs.readFileSync(path.join(ROOT,p.evidence.file),'utf8'); return evCache[p.codeFile]; }

function typeAt(p, n){ for (const r of p.rows) if (n>=r.from && n<=r.to) return r.type; return null; }

function renderCode(p){
  const lines = src(p);
  return lines.map((line,i)=>{
    const n = i+1;
    if (line.trim()==='') return '<div class="cl empty"><span class="ln">'+n+'</span><span class="tx"> </span></div>';
    const t = typeAt(p,n) || 'C';
    let html='';
    const code = line.replace(/\t/g,'    ');
    const hash = code.indexOf('#');
    const body = hash>=0 ? code.slice(0,hash) : code;
    const cmt = hash>=0 ? code.slice(hash) : '';
    let out = body.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    const trimmed = body.trim();
    if (t==='L' || /^[A-Za-z_][\w]*:/.test(trimmed)) {
      out = out.replace(/^(\s*)([A-Za-z_]\w*:)(.*)$/, '$1<span class="tok-lb">$2</span>$3');
    } else if (trimmed.startsWith('.')) {
      out = out.replace(/^(\s*)(\.\w+)/, '$1<span class="tok-dr">$2</span>');
    } else if (trimmed) {
      const m = out.match(/^(\s*)([a-z][\w.]*)/);
      if (m) {
        const cls = 'tok-'+t.toLowerCase();
        out = m[1] + '<span class="'+cls+'">' + m[2] + '</span>' + out.slice(m[0].length);
      }
    }
    html = out + (cmt ? '<span class="tok-cm">' + cmt.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;') + '</span>' : '');
    return '<div class="cl"><span class="ln">'+n+'</span><span class="tx">'+html+'</span></div>';
  }).join('\n');
}

function badge(t){ const m=TYPES[t]||TYPES.C; return '<span class="badge '+m.cls+'" title="'+m.name+'">'+m.short+'</span>'; }

function rowTable(p){
  const lines = src(p);
  const body = p.rows.map(r=>{
    const raw = lines.slice(r.from-1, r.to).map(s=>s.trimEnd());
    let shown;
    if (r.type==='C') {
      const words = raw.map(s=>s.replace(/^\s*#\s?/,'').trim())
        .filter(s=>s && !/^[=\-#·]{4,}$/.test(s))
        .join(' · ');
      shown = words.length > 78 ? words.slice(0,78) + '…' : words;
    } else {
      shown = raw.map(s=>{ const h = s.indexOf('#'); return (h>=0 ? s.slice(0,h) : s).trimEnd(); })
        .filter(s=>s.trim()!=='').join('\n');
    }
    const label = r.from===r.to ? String(r.from) : r.from+'–'+r.to;
    const esc = shown.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    const cls = r.type==='C' ? 'code-cell cmt' : 'code-cell';
    return '<tr><td class="num">'+label+'</td><td class="'+cls+'"><code>'+esc+'</code></td><td class="ty">'+badge(r.type)+'</td><td class="expl">'+r.text+'</td></tr>';
  }).join('\n');
  return '<table class="livetable"><colgroup><col style="width:7%"><col style="width:31%"><col style="width:6%"><col style="width:56%"></colgroup><thead><tr><th>Baris</th><th>Instruksi</th><th>Tipe</th><th>Penjelasan</th></tr></thead><tbody>'+body+'</tbody></table>';
}

function encTable(p){
  const d = dump(p);
  const rows = p.enc.map(e=>{
    const hex = d[e.idx-1];
    const x = decode(hex, e.idx);
    const chips = x.fields.map(([f,b,val])=>'<span class="fld"><i>'+f+'</i><b>'+b+'</b><em>'+val+'</em></span>').join('');
    return '<tr><td class="hexcell"><span class="hex">'+x.hex+'</span><span class="asmline">'+x.asm.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</span><span class="srcline">'+e.note.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</span></td><td class="bitcell">'+badge(x.kind)+'<div class="fields">'+chips+'</div></td><td class="meancell"><b>'+x.name+'</b><br>'+x.mean+'</td></tr>';
  }).join('\n');
  return '<table class="enctable"><thead><tr><th style="width:26%">Kode mesin</th><th style="width:48%">Pembagian medan (bit)</th><th style="width:26%">Arti</th></tr></thead><tbody>'+rows+'</tbody></table>';
}

function terminal(p){
  const ev = evidence(p).split('\n');
  const blank = ev.findIndex(l=>l.trim()==='');
  let outLines = ev.slice(0, blank<0?ev.length:blank);
  while (outLines.length && /^\s*\d+\s*$/.test(outLines[outLines.length-1])) outLines.pop();
  const out = outLines.join('\n');
  const rest = blank<0 ? [] : ev.slice(blank+1);
  return {out, rest};
}

function regsHtml(rest){
  const regs=[], mems=[];
  for (const l of rest){
    const t=l.trim(); if(!t) continue;
    const m = t.match(/^(\$\w+)\s+(0x[0-9a-fA-F]+)$/);
    if (m) { regs.push([m[1], m[2], parseInt(m[2],16)>>>0]); continue; }
    if (t.startsWith('Mem[')) mems.push(t);
  }
  const cells = regs.map(([n,v,d])=>'<div class="reg"><span class="rn">'+n+'</span><b>'+v+'</b><em>= '+d+'</em></div>').join('');
  const mem = mems.length? '<div class="memhead">Isi memori (data segment)</div><div class="mem">'+mems.map(s=>'<div>'+s.replace(/\t/g,' &nbsp; ')+'</div>').join('')+'</div>' : '';
  return '<div class="regs">'+cells+'</div>'+mem;
}

function section(id, num, title, sub, cls){
  return '<section class="section '+(cls||'')+'" id="'+id+'"><div class="sechead"><div class="secnum">'+num+'</div><div><h2>'+title+'</h2>'+(sub?'<p class="secsub">'+sub+'</p>':'')+'</div></div>';
}

function tocRow(id, num, title, sub){
  const pg = PAGEMAP[id] !== undefined ? PAGEMAP[id] : '—';
  return '<div class="tocrow'+(sub?' sub':'')+'"><span class="tnum">'+num+'</span><span class="ttitle"><a href="#'+id+'">'+title+'</a></span><span class="tdots"></span><span class="tpage">'+pg+'</span></div>';
}

const toc = [
  ['sec1','1','Pendahuluan &amp; Dasar Teori',false],
  ['sec2','2','Program 1 — R\u2011Type: Kalkulator Aritmetika &amp; Logika',false],
  ['sec3','3','Program 2 — I\u2011Type: Pengolahan Array &amp; Percabangan',false],
  ['sec4','4','Program 3 — J\u2011Type: Prosedur, jal, j, dan jr',false],
  ['sec5','5','Program 4 — Counter: Kombinasi R, I, dan J',false],
  ['sec6','6','Pembahasan &amp; Kesimpulan',false],
  ['sec7','A','Lampiran — Reproduksi Simulasi',false],
  ['sec8','B','Referensi',false],
];

let html = '';
html += '<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Tugas Bahasa Rakitan — MIPS</title>';
html += '<style>'+ fs.readFileSync(path.join(ROOT,'build/style.css'),'utf8') +'</style></head><body>';

/* ---------- COVER ---------- */
html += '<section class="cover">'
 + '<div class="cover-top"><span class="kicker">Tugas Individu · Bahasa Rakitan</span><span class="kicker right">MARS 4.5 · MIPS32</span></div>'
 + '<div class="cover-main">'
 + '<h1>Program<br><span class="accent">R-Type, I-Type, J-Type</span><br>dan Counter Kombinasi</h1>'
 + '<p class="cover-sub">Empat program MIPS 32-bit, dijelaskan baris per baris dan disimulasikan dengan MARS 4.5</p>'
 + '<div class="cover-rule"></div>'
 + '<table class="cover-info">'
 + '<tr><th>Nama</th><td>'+META.name+'</td></tr>'
 + '<tr><th>NIM</th><td>'+META.nim+'</td></tr>'
 + '<tr><th>Kelas</th><td>'+META.kelas+'</td></tr>'
 + '<tr><th>Mata Kuliah</th><td>'+META.course+'</td></tr>'
 + '<tr><th>Dosen</th><td>'+META.dosen+'</td></tr>'
 + '</table>'
 + '<div class="cov-cards">'
 + '<div class="cov-card"><span class="cc-tag t-r">R</span><div><b>Kalkulator aritmetika</b><em>add · sub · mult · and · or · sll · slt</em></div></div>'
 + '<div class="cov-card"><span class="cc-tag t-i">I</span><div><b>Array &amp; percabangan</b><em>lw · sw · addi · addiu · bne</em></div></div>'
 + '<div class="cov-card"><span class="cc-tag t-j">J</span><div><b>Prosedur &amp; lompatan</b><em>jal · j · jr</em></div></div>'
 + '<div class="cov-card"><span class="cc-tag t-p">∑</span><div><b>Counter 1…N</b><em>kombinasi R + I + J</em></div></div>'
 + '</div>'
 + '</div>'
 + '<div class="cover-foot"><div><span class="lbl">Simulator</span><span>'+META.tool+'</span></div><div><span class="lbl">Tanggal</span><span>'+META.date+'</span></div></div>'
 + '<div class="cover-code mono">000000 01000 01001 01010 00000 100000&nbsp;&nbsp;·&nbsp;&nbsp;add $t2, $t0, $t1&nbsp;&nbsp;·&nbsp;&nbsp;0x01095020</div>'
 + '</section>';

/* ---------- TOC ---------- */
html += '<section class="toc-page"><h2 class="tochead">Daftar Isi</h2><div class="toc">';
html += toc.map(([id,num,t])=>tocRow(id,num,t,false)).join('');
html += '</div>';
html += '<div class="toc-summary"><div class="ts-h">Cakupan tugas</div><table><colgroup><col style="width:10%"><col style="width:52%"><col style="width:24%"><col style="width:14%"></colgroup><thead><tr><th>Butir</th><th>Yang diminta</th><th>Dikerjakan di</th><th>Halaman</th></tr></thead><tbody>'
 + '<tr><td class="mono">1</td><td>Contoh program dengan instruksi R-type</td><td>Bab 2 — Program 1</td><td class="pgcell">'+(PAGEMAP['sec2']||'—')+'</td></tr>'
 + '<tr><td class="mono">2</td><td>Contoh program dengan instruksi I-type</td><td>Bab 3 — Program 2</td><td class="pgcell">'+(PAGEMAP['sec3']||'—')+'</td></tr>'
 + '<tr><td class="mono">3</td><td>Contoh program dengan instruksi J-type</td><td>Bab 4 — Program 3</td><td class="pgcell">'+(PAGEMAP['sec4']||'—')+'</td></tr>'
 + '<tr><td class="mono">4</td><td>Program counter kombinasi R, I, dan J</td><td>Bab 5 — Program 4</td><td class="pgcell">'+(PAGEMAP['sec5']||'—')+'</td></tr>'
 + '</tbody></table></div>';
html += '<div class="toc-note">Setiap entri dapat diklik untuk menuju halaman yang bersangkutan. Tabel penjelasan per baris memakai penanda tipe instruksi: '+['R','I','J','P','S','D','L','C'].map(badge).join(' ')+'</div></section>';

/* ---------- 1. TEORI ---------- */
html += section('sec1','1','Pendahuluan &amp; Dasar Teori','Mengapa instruksi MIPS dibagi menjadi tiga format','first');
html += TH.intro.map(p=>'<p>'+p+'</p>').join('');
html += '<h3>1.1 Tiga format instruksi</h3>';
html += '<div class="fmt-grid">';
for (const f of TH.formats){
  const flds = f.fields.map((x,i)=>'<span class="fb" style="flex:'+f.bits[i]+'"><b>'+x+'</b><i>'+f.bits[i]+' bit</i></span>').join('');
  html += '<div class="fmt-card fmt-'+f.name[0].toLowerCase()+'"><div class="fmt-name">'+f.name+'</div><div class="fmt-bar">'+flds+'</div><p class="fmt-mean">'+f.meaning+'</p><p class="fmt-note">'+f.note+'</p><div class="fmt-ex"><code>'+f.example+'</code><span class="mono">'+f.exampleBits+'</span><span class="mono hex">'+f.exampleHex+'</span></div></div>';
}
html += '</div>';
html += '<h3>1.2 Register yang dipakai</h3>';
html += '<table class="plain"><thead><tr><th style="width:22%">Register</th><th style="width:14%">Nomor</th><th>Peran</th></tr></thead><tbody>'+TH.registers.map(r=>'<tr><td class="mono">'+r[0]+'</td><td class="mono">'+r[1]+'</td><td>'+r[2]+'</td></tr>').join('')+'</tbody></table>';
html += '<h3>1.3 Syscall MARS yang digunakan</h3>';
html += '<table class="plain"><thead><tr><th style="width:10%">Kode</th><th style="width:26%">Layanan</th><th style="width:26%">Argumen</th><th>Efek</th></tr></thead><tbody>'+TH.syscalls.map(s=>'<tr><td class="mono">'+s[0]+'</td><td>'+s[1]+'</td><td class="mono">'+s[2]+'</td><td>'+s[3]+'</td></tr>').join('')+'</tbody></table>';
html += '<h3>1.4 Cara menjalankan di MARS</h3><ol class="steps">'+TH.mars.steps.map(s=>'<li>'+s+'</li>').join('')+'</ol>';
html += '<div class="callout"><div class="callout-h">Mode baris perintah</div><p>Selain lewat GUI, seluruh program pada dokumen ini dijalankan ulang dengan mode batch MARS agar hasilnya dapat direproduksi dan diverifikasi:</p><pre class="cmd">'+TH.mars.cli+'</pre><p class="small">'+TH.mars.cliNote+'</p></div>';
html += '</section>';

/* ---------- PROGRAMS ---------- */
const secIds = ['sec2','sec3','sec4','sec5'];
PROGS.forEach((p,pi)=>{
  const secNo = String(pi+2);
  html += section(secIds[pi], secNo, p.title, p.tagline, '');
  html += '<h3>'+secNo+'.1 Tujuan program</h3>';
  html += p.purpose.map(x=>'<p>'+x+'</p>').join('');
  html += '<h3>'+secNo+'.2 Kode sumber</h3>';
  html += '<div class="code">'+renderCode(p)+'</div>';
  html += '<h3>'+secNo+'.3 Penjelasan tiap baris</h3>';
  html += rowTable(p);
  html += '<h3>'+secNo+'.4 Encoding instruksi (hasil assembly MARS)</h3>';
  html += '<p>'+p.encNote+'</p>';
  html += encTable(p);
  html += '<h3>'+secNo+'.5 Bukti simulasi</h3>';
  const t = terminal(p);
  html += '<div class="term"><div class="term-bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span><span class="term-title">MARS 4.5 — keluaran asli eksekusi program</span></div><pre class="term-body">'+t.out.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')+'</pre></div>';
  const parsed = (function(rest){ const regs=[],mems=[]; for(const l of rest){const s=l.trim(); if(!s) continue; const m=s.match(/^(\$\w+)\s+(0x[0-9a-fA-F]+)$/); if(m){regs.push([m[1],m[2],parseInt(m[2],16)>>>0]);continue;} if(s.startsWith('Mem[')) mems.push(s);} return {regs,mems}; })(t.rest);
  html += '<div class="ev-grid"><div class="ev-card"><div class="ev-h">Keadaan akhir register</div>'+regsHtmlHTML(parsed)+'</div>';
  html += '<div class="ev-card narrow"><div class="ev-h">Jumlah instruksi</div><div class="ic">'+p.evidence.ic+'</div><div class="small">instruksi dieksekusi (opsi <span class="mono">ic</span> MARS)</div><div class="ev-h" style="margin-top:14px">Status</div><div class="ok">Program berakhir normal</div></div></div>';
  html += '<h3>'+secNo+'.6 Pembahasan</h3>';
  html += p.discussion.map(([q,a],i)=>'<div class="qa"><div class="q">'+(i+1)+'. '+q+'</div><p>'+a+'</p></div>').join('');
  html += '</section>';
});

/* ---------- 6. KESIMPULAN ---------- */
html += section('sec6','6','Pembahasan &amp; Kesimpulan','Perbandingan ketiga format dan peran masing-masing','');
html += '<p>'+TAIL.conclusion.intro+'</p>';
html += '<table class="plain cmp"><thead><tr><th style="width:22%">Aspek</th><th>R-Type</th><th>I-Type</th><th>J-Type</th></tr></thead><tbody>'+TAIL.conclusion.table.map(r=>'<tr><td class="lead">'+r[0]+'</td><td>'+r[1]+'</td><td>'+r[2]+'</td><td>'+r[3]+'</td></tr>').join('')+'</tbody></table>';
html += TAIL.conclusion.points.map(([h,p])=>'<div class="qa"><div class="q">'+h+'</div><p>'+p+'</p></div>').join('');

/* ---------- 7. LAMPIRAN ---------- */
html += section('sec7','A','Lampiran — Reproduksi Simulasi','Perintah yang dipakai dan jumlah instruksi tiap program','');
html += '<p>'+TAIL.appendix.intro+'</p>';
html += '<table class="plain"><thead><tr><th style="width:6%">No</th><th style="width:20%">Berkas</th><th>Perintah</th><th style="width:12%">Instruksi</th></tr></thead><tbody>'
 + TAIL.appendix.rows.map(r=>'<tr><td class="mono">'+r[0]+'</td><td class="mono">'+r[1]+'</td><td class="mono smallcmd">'+r[2]+'</td><td class="mono">'+r[3]+'</td></tr>').join('')+'</tbody></table>';
html += '<div class="callout"><div class="callout-h">Catatan kejujuran data</div><p>'+TAIL.appendix.note+'</p></div>';

/* ---------- 8. REFERENSI ---------- */
html += section('sec8','B','Referensi','','cont');
html += '<ol class="refs">'+TAIL.refs.map(r=>'<li>'+r+'</li>').join('')+'</ol>';
html += '</section>';

html += '</body></html>';

function regsHtmlHTML(parsed){
  const cells = parsed.regs.map(([n,v,d])=>'<div class="reg"><span class="rn">'+n+'</span><b>'+v+'</b><em>= '+d+'</em></div>').join('');
  const mem = parsed.mems.length? '<div class="memhead">Isi memori (data segment)</div><div class="mem">'+parsed.mems.map(s=>'<div>'+s.replace(/\t/g,' &nbsp; ')+'</div>').join('')+'</div>' : '';
  return '<div class="regs">'+cells+'</div>'+mem;
}

html = html.replace(/([RIJ])-(type|Type)/g, '$1\u2011$2');
fs.writeFileSync(path.join(ROOT,'out/tugas.html'), html);
console.log('html written', html.length);
