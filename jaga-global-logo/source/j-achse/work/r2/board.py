# board.py out.png name1 name2 ...  (expects name-d.svg / name-l.svg) -> rows: 300px light, 64/32/16 px scale1 (x4 nearest) dark+light
import sys, subprocess, os
from PIL import Image, ImageDraw
T = __import__('os').path.join(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..'), '..', 'werkzeuge', 'render.js')
out, names = sys.argv[1], sys.argv[2:]
def r(svg, w, bg):
    o = f'_r_{os.path.basename(svg)}_{w}_{bg.strip("#")}.png'
    subprocess.run(['node', T, svg, o, str(w), bg, '1'], check=True, capture_output=True)
    return Image.open(o).convert('RGB')
cols = []
for n in names:
    big = r(f'{n}-l.svg', 300, 'white')
    small = []
    for w in (64, 32, 16):
        for v, bg in (('d', '#060606'), ('l', 'white')):
            im = r(f'{n}-{v}.svg', w, bg); f = 4 if w < 64 else 2
            small.append(im.resize((im.width * f, im.height * f), Image.NEAREST))
    H = big.height + 20 + sum(max(a.height, b.height) + 8 for a, b in zip(small[::2], small[1::2])) + 20
    W = max(big.width, max(a.width + b.width + 8 for a, b in zip(small[::2], small[1::2])))
    c = Image.new('RGB', (W, H), (128, 128, 128)); c.paste(big, (0, 0)); y = big.height + 8
    ImageDraw.Draw(c).text((4, big.height - 14), n, fill=(200, 0, 0))
    for a, b in zip(small[::2], small[1::2]):
        c.paste(a, (0, y)); c.paste(b, (a.width + 8, y)); y += max(a.height, b.height) + 8
    cols.append(c)
W = sum(c.width + 12 for c in cols); H = max(c.height for c in cols)
B = Image.new('RGB', (W, H), (90, 90, 90)); x = 0
for c in cols: B.paste(c, (x, 0)); x += c.width + 12
B.save(out); print('wrote', out, B.size)
