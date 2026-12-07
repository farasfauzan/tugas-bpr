
from PIL import Image
for f in ['01','02','03','04']:
    p = 'evidence/ss/run_%s.png' % f
    im = Image.open(p).convert('RGB')
    w, h = im.size
    px = im.load()
    bg = px[w//2, int(h*0.8)]
    last = 0
    for y in range(h-30, 30, -1):
        cnt = 0
        for x in range(30, w-40, 5):
            r, g, b = px[x, y]
            if abs(r-bg[0]) + abs(g-bg[1]) + abs(b-bg[2]) > 80:
                cnt += 1
        if cnt > 8:
            last = y
            break
    out = im.crop((0, 0, w, min(h, last + 45)))
    out.save(p)
    print(f, (w, h), '->', out.size)
