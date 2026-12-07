import sys, json, subprocess, os
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..'))
import jmark, geom
from PIL import Image
T = __import__('os').path.join(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..'), '..', 'werkzeuge', 'render.js')
F16 = dict(cx=8, cy=8, R=7, ring=2, pole=2, line=1, wb=1, stem_r=10, stem_top=1.5, bowl_w=4, bowl_y=10, bowl_bottom=12,
           k_out=0.615, k_in=0.645, term_y=10, lead=0, eq_cx=8, eq_cy=7.5, eq_rx=7, eq_ry=0, eq_t=1, eq_gap=1, right_stub=True, rx=3)
F32 = dict(cx=16, cy=16, R=14, ring=4, pole=3.5, line=3, wb=3, stem_r=20, stem_top=3, bowl_w=10, bowl_y=19.5, bowl_bottom=24,
           k_out=0.615, k_in=0.645, term_y=19, lead=0.5, eq_cx=16, eq_cy=13.5, eq_rx=11.6, eq_ry=2, eq_t=3, eq_gap=2, right_stub=True, rx=6)
def build(base, over, name, size):
    p = dict(base); p.update(over)
    g, q = jmark.union(p, min_len=0.02)
    d = geom.path_to_d(g)
    r, _ = jmark.clearances(p)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}"><rect width="{size}" height="{size}" rx="{p["rx"]}" fill="#060606"/>'
           f'<path fill="#c9ced6" d="{d}"/></svg>')
    open(name + '.svg', 'w').write(svg)
    return {k: round(v[0], 2) for k, v in r.items()}
def render(name, w, scale_up, bg='#808080'):
    o = f'_{name}_{w}.png'
    subprocess.run(['node', T, name + '.svg', o, str(w), bg, '1'], check=True, capture_output=True)
    im = Image.open(o).convert('RGB'); return im.resize((im.width * scale_up, im.height * scale_up), Image.NEAREST)
if __name__ == '__main__':
    out = sys.argv[1]; specs = json.loads(sys.argv[2])   # [[base, over, name], ...]
    ims = []
    for base, over, name in specs:
        B = F16 if base == 16 else F32
        print(name, build(B, over, name, base))
        row = [render(name, base, 8 if base == 16 else 4), render(name, base, 8 if base == 16 else 4, 'white'), render(name, 48, 3), render(name, 256, 1)]
        ims.append(row)
    W = max(sum(i.width + 10 for i in row) for row in ims); H = sum(max(i.height for i in row) + 10 for row in ims)
    B = Image.new('RGB', (W, H), (60, 60, 60)); y = 0
    for row in ims:
        x = 0
        for i in row: B.paste(i, (x, y)); x += i.width + 10
        y += max(i.height for i in row) + 10
    B.save(out); print('wrote', out, B.size)
