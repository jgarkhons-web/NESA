import sys; sys.path.insert(0, 'entwuerfe/dotglobe')
from geom import *
V = [
  ('A t23 red', dict(rows=rows_standard(30, 60), tilt=23.4, depth_min=0.35), dict(d0=0.16, rmin=0.35)),
  ('B t30 red', dict(rows=rows_standard(30, 60), tilt=30, depth_min=0.35), dict(d0=0.16, rmin=0.35)),
  ('C t23 red stagger', dict(rows=rows_standard(30, 60, stagger=True), tilt=23.4, depth_min=0.35), dict(d0=0.16, rmin=0.35)),
  ('D t23 red shrink.2', dict(rows=rows_standard(30, 60), tilt=23.4, depth_min=0.35), dict(d0=0.17, rmin=0.35, shrink=0.2)),
  ('E t23 red dmin.25', dict(rows=rows_standard(30, 60), tilt=23.4, depth_min=0.25), dict(d0=0.16, rmin=0.35)),
  ('F t23 red rmin.5', dict(rows=rows_standard(30, 60), tilt=23.4, depth_min=0.35), dict(d0=0.16, rmin=0.5)),
  ('G t18 red', dict(rows=rows_standard(30, 60), tilt=18, depth_min=0.35), dict(d0=0.16, rmin=0.35)),
  ('H t23 full60', dict(rows=rows_standard(30, 30), tilt=23.4, depth_min=0.35), dict(d0=0.14, rmin=0.35)),
]
cell = 260; cols = 4
rows_n = (len(V) + cols - 1) // cols
W = cell * cols; H = cell * rows_n
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#060606"/>']
for i, (name, g, dp) in enumerate(V):
    nd = graticule(**g); dl = dots(nd, R=100, **dp)
    ox = (i % cols) * cell + cell / 2; oy = (i // cols) * cell + cell / 2
    d = ' '.join(e['d'] for e in dl)
    bb = bbox(dl); mg = min_gap(dl)
    out.append(f'<g transform="translate({ox} {oy})"><circle r="100" fill="none" stroke="#222"/><path d="{d}" fill="#c9ced6"/></g>')
    out.append(f'<text x="{ox}" y="{oy+cell/2-12}" fill="#888" font-size="11" font-family="monospace" text-anchor="middle">{name} n={len(dl)} gap={mg[0]:.1f} h={bb[3]-bb[1]:.0f}</text>')
out.append('</svg>')
open('iter/proto3.svg', 'w').write('\n'.join(out))
