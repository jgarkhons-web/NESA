import sys; sys.path.insert(0, 'entwuerfe/dotglobe')
from geom import *
variants = [
  dict(name='A tilt15 cmin.35', tilt=15, cos_min=0.35, d0=0.16, rmin=0.35),
  dict(name='B tilt23 cmin.35', tilt=23.4, cos_min=0.35, d0=0.16, rmin=0.35),
  dict(name='C tilt30 cmin.35', tilt=30, cos_min=0.35, d0=0.16, rmin=0.35),
  dict(name='D tilt40 cmin.35', tilt=40, cos_min=0.35, d0=0.16, rmin=0.35),
  dict(name='E tilt23 cmin.25 circles', tilt=23.4, cos_min=0.25, d0=0.15, rmin=1.0),
  dict(name='F tilt23 cmin.25 shrink', tilt=23.4, cos_min=0.25, d0=0.18, rmin=0.4, shrink=0.4),
  dict(name='G tilt23 roll-20', tilt=23.4, roll=-20, cos_min=0.35, d0=0.16, rmin=0.35),
  dict(name='H tilt23 lon_off15', tilt=23.4, lon_off=15, cos_min=0.35, d0=0.16, rmin=0.35),
]
cell = 260; cols = 4
rows = (len(variants) + cols - 1) // cols
W = cell * cols; H = cell * rows
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#060606"/>']
for i, v in enumerate(variants):
    v = dict(v); name = v.pop('name')
    paths, bb = dot_globe(R=100, **v)
    ox = (i % cols) * cell + cell / 2; oy = (i // cols) * cell + cell / 2
    d = ' '.join(paths)
    out.append(f'<g transform="translate({ox} {oy})"><circle r="100" fill="none" stroke="#222"/><path d="{d}" fill="#c9ced6"/></g>')
    out.append(f'<text x="{ox}" y="{oy+cell/2-12}" fill="#888" font-size="11" font-family="monospace" text-anchor="middle">{name} n={len(paths)}</text>')
out.append('</svg>')
open('iter/proto2.svg', 'w').write('\n'.join(out))
print('ok')
