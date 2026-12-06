import sys; sys.path.insert(0, 'entwuerfe/dotglobe')
from geom import *
def rows20(pole60=40, pole80=None):
    r = [(90,0,0)]
    if pole80: r.append((80, pole80, 0))
    r += [(60, pole60, 0)]
    for lat in (40, 20, 0, -20, -40): r.append((lat, 20, 0))
    r += [(-60, pole60, 0), (-90, 0, 0)]
    return r
def rows18():
    r = [(90,0,0), (72, 60, 0), (54, 36, 0)]
    for lat in (36, 18, 0, -18, -36): r.append((lat, 18, 0))
    r += [(-54, 36, 0), (-72, 60, 0), (-90,0,0)]
    return r
V = [
  ('A t23 s20 dmin.35', dict(rows=rows20(40), tilt=23.4, depth_min=0.35), dict(d0=0.11, rmin=0.7)),
  ('B t23 s20 dmin.28', dict(rows=rows20(40), tilt=23.4, depth_min=0.28), dict(d0=0.11, rmin=0.7)),
  ('C t28 s20', dict(rows=rows20(40), tilt=28, depth_min=0.35), dict(d0=0.11, rmin=0.7)),
  ('D t18 s20', dict(rows=rows20(40), tilt=18, depth_min=0.35), dict(d0=0.11, rmin=0.7)),
  ('E t23 s20 circles', dict(rows=rows20(40), tilt=23.4, depth_min=0.35), dict(d0=0.11, rmin=1.0)),
  ('F t23 s20 pole60=60', dict(rows=rows20(60), tilt=23.4, depth_min=0.35), dict(d0=0.12, rmin=0.7)),
  ('G t23 s18', dict(rows=rows18(), tilt=23.4, depth_min=0.35), dict(d0=0.10, rmin=0.7)),
  ('H t23 s20 shrink.25', dict(rows=rows20(40), tilt=23.4, depth_min=0.35), dict(d0=0.125, rmin=0.75, shrink=0.25)),
]
cell = 260; cols = 4
rows_n = (len(V) + cols - 1) // cols
W = cell * cols; H = cell * rows_n
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#060606"/>']
for i, (name, g, dp) in enumerate(V):
    nd = graticule(**g); dl = dots(nd, R=100, **dp)
    ox = (i % cols) * cell + cell / 2; oy = (i // cols) * cell + cell / 2
    d = ' '.join(e['d'] for e in dl)
    bb = bbox(dl); mg = min_gap(dl); h = bb[3]-bb[1]
    mind = min(2*e['ar'] for e in dl)
    out.append(f'<g transform="translate({ox} {oy})"><circle r="100" fill="none" stroke="#222"/><path d="{d}" fill="#c9ced6"/></g>')
    out.append(f'<text x="{ox}" y="{oy+cell/2-12}" fill="#888" font-size="10" font-family="monospace" text-anchor="middle">{name} n={len(dl)} gap={mg[0]/h*24:.2f}/24 mind={mind/h*24:.2f}/24 h={h:.0f}</text>')
out.append('</svg>')
open('iter/proto4.svg', 'w').write('\n'.join(out))
