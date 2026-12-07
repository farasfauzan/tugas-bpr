
import zipfile, re, shutil, os
src = 'Tugas-Bahasa-Rakitan-MIPS.docx'
tmp = 'out/_strip.docx'
zin = zipfile.ZipFile(src)
names = zin.namelist()
drop = {'word/commentsExtensible.xml', 'word/commentsIds.xml', 'word/comments.xml'}
data = {n: zin.read(n) for n in names}
zin.close()

rels = data['word/_rels/document.xml.rels'].decode('utf-8')
rels_new = re.sub(r'<Relationship[^>]*Target="(commentsExtensible|commentsIds|comments)\.xml"[^>]*/>', '', rels)
data['word/_rels/document.xml.rels'] = rels_new.encode('utf-8')

ct = data['[Content_Types].xml'].decode('utf-8')
ct_new = re.sub(r'<Override[^>]*PartName="/(word/commentsExtensible|word/commentsIds|word/comments)\.xml"[^>]*/>', '', ct)
data['[Content_Types].xml'] = ct_new.encode('utf-8')

zout = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED)
for n in names:
    if n in drop: continue
    zout.writestr(n, data[n])
zout.close()
shutil.move(tmp, src)
print('ok', os.path.getsize(src))
