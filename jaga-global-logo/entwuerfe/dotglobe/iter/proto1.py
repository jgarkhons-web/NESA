import sys; sys.path.insert(0, 'entwuerfe/dotglobe')
from geom import *
variants = [
  dict(name='A 30deg 25 circles', step=30, cos_min=0.0, d0=0.16, shrink=0.0, rmin=1.0),
  dict(name='B 30deg 21 circles', step=30, cos_min=0.4, d0=0.16, shrink=0.0, rmin=1.0),
  dict(name='C 30deg 21 ellipse pure', step=30, cos_min=0.4, d0=0.17, shrink=0.0, rmin=0.0),
  dict(name='D 30deg 21 ellipse soft', step=30, cos_min=0.4, d0=0.17, shrink=0.0, rmin=0.35),
  dict(name='E 30deg 25 ellipse soft', step=30, cos_min=0.0, d0=0.17, shrink=0.0, rmin=0.35),
  dict(name='F 30deg 21 shrink+ell', step=30, cos_min=0.4, d0=0.19, shrink=0.35, rmin=0.45),
  dict(name='G 45deg 9 circles', step=45, lat_max=45, lon_max=45, cos_min=0.0, d0=0.22, shrink=0.0, rmin=1.0),
  dict(name='H 45deg 9 ell soft', step=45, lat_max=45, lon_max=45, cos_min=0.0, d0=0.24, shrink=0.0, rmin=0.4),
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
    out.append(f'<g transform="translate({ox} {oy})"><path d="{d}" fill="#c9ced6"/></g>')
    out.append(f'<text x="{ox}" y="{oy+cell/2-12}" fill="#888" font-size="11" font-family="monospace" text-anchor="middle">{name}</text>')
out.append('</svg>')
open('iter/proto1.svg', 'w').write('\n'.join(out))
print('ok')
