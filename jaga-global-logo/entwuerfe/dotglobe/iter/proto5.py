import sys, math; sys.path.insert(0, 'entwuerfe/dotglobe')
sys.path.insert(0, 'source/werkzeuge')
from geom import *
from shapes import seg, arc
TILT = 23.4
SPAN = {90: 0, 60: 80, 40: 60, 20: 60, 0: 60, -20: 40, -40: 20}
STEP = {60: 40}
def field():
    nd = []
    for lat, span in SPAN.items():
        if lat == 90: nd.append((*project(90, 0, TILT), 90, 0)); continue
        st = STEP.get(lat, 20)
        for k in range(-span, span + 1, st):
            x, y, d = project(lat, k, TILT); nd.append((x, y, d, lat, k))
    return nd
R = 100
def jline_paths(w, R=R):
    """Prime meridian (straight, x=0) from pole to equator crossing + left quarter of the equator ellipse to the limb."""
    T = math.radians(TILT)
    ytop = -math.cos(T) * R; yeq = math.sin(T) * R
    # elliptical quarter arc from (0, yeq) to (-R, 0), semi axes R (x) and R sinT (y): approximate by ellipse_ring-like offset arcs
    # build as polyline offset for simplicity (fill only)
    n = 40; pts = []
    for i in range(n + 1):
        a = math.pi / 2 + (math.pi / 2) * i / n     # param from 90deg (bottom) to 180deg (left)
        pts.append((R * math.cos(a), R * math.sin(T) * math.sin(a)))
    # offset curve
    def normal(i):
        p0 = pts[max(i - 1, 0)]; p1 = pts[min(i + 1, n)]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy); return (-dy / L, dx / L)
    outer = [(p[0] + normal(i)[0] * w / 2, p[1] + normal(i)[1] * w / 2) for i, p in enumerate(pts)]
    inner = [(p[0] - normal(i)[0] * w / 2, p[1] - normal(i)[1] * w / 2) for i, p in enumerate(pts)]
    d = 'M' + ' L'.join(f'{f(x)} {f(y)}' for x, y in outer) + ' L' + ' L'.join(f'{f(x)} {f(y)}' for x, y in reversed(inner)) + 'Z'
    stem = seg(0, ytop, 0, yeq, w, 'butt')
    return [stem, d], pts
def dist_to_J(cx, cy, pts, ytop, yeq):
    dstem = abs(cx) if ytop <= cy <= yeq else math.hypot(cx, cy - (ytop if cy < ytop else yeq))
    darc = min(math.hypot(cx - x, cy - y) for x, y in pts)
    return min(dstem, darc)

nd = field()
panels = []
# 1 pure
dl = dots(nd, R, d0=0.11, rmin=0.7); panels.append(('pure', [(' '.join(e['d'] for e in dl), '#c9ced6')]))
# 2 shrink
dl2 = dots(nd, R, d0=0.12, rmin=0.7, shrink=0.18); panels.append(('shrink .18', [(' '.join(e['d'] for e in dl2), '#c9ced6')]))
# 3 J emphasis: lon 0 column + (-40,-20), (-20,-40), (0,-60)?? -> hook via grid nodes
Jset = {(90,0),(60,0),(40,0),(20,0),(0,0),(-20,0),(-40,0),(-40,-20),(-20,-40),(0,-60)}
big = [e for e in dl if (e['lat'], e['lon']) in Jset]; rest = [e for e in dl if (e['lat'], e['lon']) not in Jset]
dlb = dots([n for n in nd if (n[3], n[4]) in Jset], R, d0=0.14, rmin=0.75)
panels.append(('J emphasis', [(' '.join(e['d'] for e in rest), '#8d95a1'), (' '.join(e['d'] for e in dlb), '#f2f4f7')]))
# 4 solid J
w = 13
jp, pts = jline_paths(w)
T = math.radians(TILT); ytop = -math.cos(T) * R; yeq = math.sin(T) * R
keep = [e for e in dl if dist_to_J(e['cx'], e['cy'], pts, ytop, yeq) - e['at'] - w/2 >= 8]
panels.append(('solid J', [(' '.join(e['d'] for e in keep), '#c9ced6'), (' '.join(jp), '#f2f4f7')]))
cell = 400; W = cell * 4; H = cell
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#060606"/>']
for i, (name, layers) in enumerate(panels):
    ox = i * cell + cell / 2; oy = cell / 2
    out.append(f'<g transform="translate({ox} {oy}) scale(1.5)">' + ''.join(f'<path d="{d}" fill="{c}"/>' for d, c in layers) + '</g>')
    out.append(f'<text x="{ox}" y="{H-14}" fill="#888" font-size="12" font-family="monospace" text-anchor="middle">{name}</text>')
out.append('</svg>')
open('iter/proto5.svg', 'w').write('\n'.join(out))
print(len(dl), 'dots; min gap', round(min_gap(dl)[0], 1), 'h', round(bbox(dl)[3]-bbox(dl)[1], 1))
