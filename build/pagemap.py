
import fitz, json
doc = fitz.open('out/final_raw.pdf')
heads = [('sec1','Pendahuluan'),('sec2','Program 1'),('sec3','Program 2'),('sec4','Program 3'),
         ('sec5','Program 4'),('sec6','Pembahasan & Kesimpulan'),('sec7','Lampiran')]
out={}
for k,h in heads:
    for i in range(2, doc.page_count):
        d = doc[i].get_text('dict'); top=[]
        for b in d['blocks']:
            if b.get('type')!=0: continue
            if b['bbox'][1] < 130:
                top.append(' '.join(s['text'] for l in b['lines'] for s in l['spans']))
        if h in ' '.join(top):
            out[k]=i+1
            break
for i in range(2, doc.page_count):
    if 'Patterson' in doc[i].get_text():
        out['sec8']=i+1
        break
print(json.dumps(out))
open('build/pagemap.json','w').write(json.dumps(out))
