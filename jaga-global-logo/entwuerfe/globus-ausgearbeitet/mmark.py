"""MERIDIAN mark geometry (JAGA Global). Pure construction, no sampling in the output:
the mark = outer disc minus three counters (left crescent, right crescent, meridian lens).
Every edge is an exact elliptical/circular arc (cubic, <= 90 deg per piece) or a straight line.

Grid: H = 64 = outer diameter, centre (32, 32), y down. Parametric angle t: point = (cx + rx cos t, cy + ry sin t),
t = 0 at 3 o'clock, increasing clockwise on screen.
"""
import math
import pathops
import geom

TAU = 2 * math.pi


# ---------------------------------------------------------------- ellipse helpers
def E(c, t):
    cx, cy, rx, ry = c
    return (cx + rx * math.cos(t), cy + ry * math.sin(t))


def dE(c, t):
    cx, cy, rx, ry = c
    return (-rx * math.sin(t), ry * math.cos(t))


def normal(c, t):
    """outward unit normal of ellipse c at parameter t"""
    cx, cy, rx, ry = c
    nx, ny = ry * math.cos(t), rx * math.sin(t)
    n = math.hypot(nx, ny)
    return (nx / n, ny / n)


def inside(c, p):
    cx, cy, rx, ry = c
    return ((p[0] - cx) / rx) ** 2 + ((p[1] - cy) / ry) ** 2 < 1.0


def foot(c, p, lo=0.0, hi=TAU, n=1440):
    """(t, distance) of the point of ellipse c nearest to p (dense scan + golden refinement)"""
    best_t, best_d = lo, 1e18
    for i in range(n + 1):
        t = lo + (hi - lo) * i / n
        q = E(c, t)
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        if d < best_d:
            best_t, best_d = t, d
    a, b = best_t - (hi - lo) / n, best_t + (hi - lo) / n
    g = (math.sqrt(5) - 1) / 2
    f = lambda t: math.dist(E(c, t), p)
    for _ in range(80):
        m1 = b - g * (b - a); m2 = a + g * (b - a)
        if f(m1) < f(m2): b = m2
        else: a = m1
    t = (a + b) / 2
    return t, f(t)


def arc_segs(c, t0, t1):
    """elliptical arc t0 -> t1 as cubic segments [('C', p0, p1, p2, p3)], each <= 90 deg (affine image of a circle arc)"""
    n = max(1, math.ceil(abs(t1 - t0) / (math.pi / 2) - 1e-9))
    out = []
    for i in range(n):
        a = t0 + (t1 - t0) * i / n
        b = t0 + (t1 - t0) * (i + 1) / n
        k = 4.0 / 3.0 * math.tan((b - a) / 4)
        p0, p3 = E(c, a), E(c, b)
        d0, d3 = dE(c, a), dE(c, b)
        out.append(('C', p0, (p0[0] + k * d0[0], p0[1] + k * d0[1]), (p3[0] - k * d3[0], p3[1] - k * d3[1]), p3))
    return out


KAPPA = 0.5522847498


def super_ellipse_segs(c, k):
    """closed ellipse-like contour from four cubics with handle ratio k (k = KAPPA: ellipse; larger: blunter ends,
    tip radius = 3 k^2 rx^2 / (2 ry (1 - k)))"""
    cx, cy, rx, ry = c
    P = [(cx - rx, cy), (cx, cy - ry), (cx + rx, cy), (cx, cy + ry)]
    out = []
    for i in range(4):
        p0, p3 = P[i], P[(i + 1) % 4]
        if i % 2 == 0:   # from a side point to a pole: leave vertically, arrive horizontally
            h1 = (p0[0], p0[1] + (p3[1] - p0[1]) * k); h2 = (p3[0] + (p0[0] - p3[0]) * k, p3[1])
        else:
            h1 = (p0[0] + (p3[0] - p0[0]) * k, p0[1]); h2 = (p3[0], p3[1] + (p0[1] - p3[1]) * k)
        out.append(('C', p0, h1, h2, p3))
    return out


def line(p, q):
    return [('L', p, q)]


def ellipse_segs(c, start=math.pi, cw=True):
    return arc_segs(c, start, start + (TAU if cw else -TAU))


def mirror_x(segs, axis=32.0):
    """mirror about x = axis and reverse (keeps the winding direction)"""
    m = lambda p: (2 * axis - p[0], p[1])
    out = []
    for s in reversed(segs):
        pts = [m(p) for p in s[1:]]
        out.append((s[0],) + tuple(reversed(pts)))
    return out


def mirror_y(segs, axis=32.0):
    m = lambda p: (p[0], 2 * axis - p[1])
    out = []
    for s in reversed(segs):
        pts = [m(p) for p in s[1:]]
        out.append((s[0],) + tuple(reversed(pts)))
    return out


def signed_area(segs, steps=16):
    pts = []
    for s in segs:
        if s[0] == 'L':
            pts.append(s[1])
        else:
            p0, p1, p2, p3 = s[1:]
            for i in range(steps):
                t = i / steps; mt = 1 - t
                pts.append((mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0],
                            mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]))
    a = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        a += x0 * y1 - x1 * y0
    return a / 2


def reverse(segs):
    return [(s[0],) + tuple(reversed(s[1:])) for s in reversed(segs)]


def to_pathops(contours, scale=1.0, dx=0.0, dy=0.0):
    p = pathops.Path(); pen = p.getPen()
    T = lambda q: (q[0] * scale + dx, q[1] * scale + dy)
    for segs in contours:
        pen.moveTo(T(segs[0][1]))
        for s in segs:
            if s[0] == 'L':
                pen.lineTo(T(s[2]))
            else:
                pen.curveTo(T(s[2]), T(s[3]), T(s[4]))
        pen.closePath()
    return p


# ---------------------------------------------------------------- fillet between ring-inner (counter inside) and meridian-outer (counter outside)
def fillet(E1, E2, r, t_lo, t_hi):
    """circle of radius r tangent to E1 (from inside) and E2 (from outside), searched along E1 for t in [t_lo, t_hi]
    (from the open side towards the tip). Returns dict(C, T1, t1, T2, t2)."""
    def f(t):
        p = E1[:2]
        q = E(E1, t); n = normal(E1, t)
        cpt = (q[0] - r * n[0], q[1] - r * n[1])
        s, d = foot(E2, cpt, math.pi * 0.5, math.pi * 2, 1440)
        sd = -d if inside(E2, cpt) else d
        return sd - r, cpt, s
    N = 400
    prev = None
    for i in range(N + 1):
        t = t_lo + (t_hi - t_lo) * i / N
        v = f(t)[0]
        if prev is not None and (prev[1] > 0) != (v > 0):
            a, b = prev[0], t
            for _ in range(60):
                m = (a + b) / 2
                if (f(a)[0] > 0) == (f(m)[0] > 0): a = m
                else: b = m
            t = (a + b) / 2
            _, C, s = f(t)
            return dict(C=C, T1=E(E1, t), t1=t, T2=E(E2, s), t2=s, r=r)
        prev = (t, v)
    raise ValueError('no fillet found')


def circle_arc_segs(C, r, p_from, p_to):
    """shorter circular arc around C from p_from to p_to"""
    a0 = math.atan2(p_from[1] - C[1], p_from[0] - C[0])
    a1 = math.atan2(p_to[1] - C[1], p_to[0] - C[0])
    d = (a1 - a0 + math.pi) % TAU - math.pi
    return arc_segs((C[0], C[1], r, r), a0, a0 + d)


# ---------------------------------------------------------------- the master mark
def derive(p):
    """all derived dimensions of the mark from the parameter dict p (grid units)"""
    R = p['R']; c = 32.0
    a1, b1 = R - p['ring'], R - p['pole']                   # ring counter (inner ellipse)
    rx_o = p['mer_rx'] + p['mer_w'] / 2                      # meridian outer / inner half-widths at the equator
    rx_i = p['mer_rx'] - p['mer_w'] / 2
    ry_i = b1 - p['neck']                                    # lens tip sits `neck` below the ring's inner edge
    ry_o = b1 + p['land']                                    # outer edge lands `land` deep in the ring
    e = p['eq_w']
    x_end = c - rx_o - p['gap']                              # stub end (left)
    return dict(c=c, R=R, a1=a1, b1=b1, rx_o=rx_o, rx_i=rx_i, ry_i=ry_i, ry_o=ry_o, e=e, x_end=x_end,
                E1=(c, c, a1, b1), E2=(c, c, rx_o, ry_o), E3=(c, c, rx_i, ry_i), outer=(c, c, R, R))


def mark_contours(p):
    """[outer, left counter, right counter, lens] as segment lists (grid units) + info"""
    g = derive(p)
    c, E1, E2, E3 = g['c'], g['E1'], g['E2'], g['E3']
    e = g['e']
    alpha = math.asin((e / 2) / g['b1'])
    tA = math.pi + alpha                                     # stub top edge meets the ring (left, above the equator)
    A = E(E1, tA)
    fl = fillet(E1, E2, p['fillet'], tA + 0.02, 1.5 * math.pi)
    C, T1, t1, T2, t2 = fl['C'], fl['T1'], fl['t1'], fl['T2'], fl['t2']
    # left counter, upper half: A -> ring -> T1 -> fillet -> T2 -> meridian down to its leftmost point (t = pi)
    upper = arc_segs(E1, tA, t1) + circle_arc_segs(C, p['fillet'], T1, T2) + arc_segs(E2, t2, math.pi)
    lower = mirror_y(upper, c)                               # meridian leftmost -> ... -> ring at A' (below)
    A_low = (A[0], 2 * c - A[1])
    B_low = (g['x_end'], c + e / 2); B_up = (g['x_end'], c - e / 2)
    left = upper + lower + line(A_low, B_low) + line(B_low, B_up) + line(B_up, A)
    right = mirror_x(left, c)
    lens = super_ellipse_segs(E3, p.get('k_lens', KAPPA))
    outer = ellipse_segs(g['outer'])
    # windings: outer one way, all holes the other (nonzero == evenodd)
    if signed_area(outer) < 0: outer = reverse(outer)
    holes = []
    for h in (left, right, lens):
        holes.append(reverse(h) if signed_area(h) > 0 else h)
    info = dict(g, fillet=fl, A=A, alpha=alpha)
    return [outer] + holes, info


def measure(p, step=0.02):
    """measured widths and clearances of the mark (grid units)"""
    cont, info = mark_contours(p)
    g = info; c = g['c']
    out = {}
    out['ring side'] = p['ring']; out['ring pole'] = p['pole']
    out['equator'] = p['eq_w']
    out['meridian at equator'] = p['mer_w']
    # meridian thickness along its visible part: from the inner (lens) edge to the outer edge, between the equator
    # and the height of the fillet's tangent point on the meridian
    yT = g['fillet']['T2'][1]
    mn = 1e9
    for i in range(0, 401):
        t = math.pi + (0.5 * math.pi) * i / 400            # left upper quarter of the lens edge
        q = E(g['E3'], t)
        if q[1] < yT: continue
        _, d = foot(g['E2'], q, math.pi * 0.9, math.pi * 1.6, 600)
        mn = min(mn, d)
    out['meridian min (visible part)'] = mn
    out['meridian at the pole (lens tip -> ring)'] = p['neck']
    out['knock-out gap stub -> meridian'] = p['gap']
    out['stub visible length'] = g['x_end'] - g['A'][0]
    out['crescent width at the equator'] = g['a1'] - g['rx_o']
    out['lens width'] = 2 * g['rx_i']
    k = p.get('k_lens', KAPPA)
    out['lens tip radius'] = 3 * k * k * g['rx_i'] ** 2 / (2 * g['ry_i'] * (1 - k))
    out['fillet radius'] = p['fillet']
    # free height of the crescent above the stub (stub top edge -> lowest point of the upper fillet)
    out['counter above stub (stub top -> fillet)'] = (c - g['e'] / 2) - (g['fillet']['C'][1] - p['fillet'])
    out['fillet centre y'] = g['fillet']['C'][1]
    return out, cont, info


# ---------------------------------------------------------------- pixel cuts (16/24/32/48): separate drawings on the pixel grid
def stadium_segs(cx, cy, hw, h, top, bot=None, k=KAPPA):
    """vertical 'stadium': straight sides x = cx +- hw between cy - h and cy + h, elliptical caps (handle ratio k)
    reaching cy - top / cy + bot. h = 0 -> plain ellipse."""
    bot = top if bot is None else bot
    P = [(cx - hw, cy - h), (cx, cy - top), (cx + hw, cy - h), (cx + hw, cy + h), (cx, cy + bot), (cx - hw, cy + h)]
    segs = []
    # left-top cap: from (cx-hw, cy-h) up to (cx, cy-top)
    def cap(p0, p3, vertical_first):
        if vertical_first:
            h1 = (p0[0], p0[1] + (p3[1] - p0[1]) * k); h2 = (p3[0] + (p0[0] - p3[0]) * k, p3[1])
        else:
            h1 = (p0[0] + (p3[0] - p0[0]) * k, p0[1]); h2 = (p3[0], p3[1] + (p0[1] - p3[1]) * k)
        return ('C', p0, h1, h2, p3)
    segs.append(cap(P[0], P[1], True)); segs.append(cap(P[1], P[2], False))
    if h > 0: segs.append(('L', P[2], P[3]))
    segs.append(cap(P[3], P[4], True)); segs.append(cap(P[4], P[5], False))
    if h > 0: segs.append(('L', P[5], P[0]))
    return segs


def rect(x0, y0, x1, y1):
    return geom.rect_path(x0, y0, x1, y1)


def pixel_cut(s):
    """s: N, R, ring, pole, mxo/mxi (meridian outer/inner half-width), mh (half length of the straight part),
    myo (outer cap reach from the centre), myi (lens tip), ko/ki (cap handle ratios), e0/e1 (equator rows, absolute y),
    xe (stub end: distance from the centre), cut (crescents end at this distance from the centre: flat, on a pixel row),
    lcut (lens ends here, optional). Returns (path, parts)."""
    N = s['N']; c = N / 2.0; cy = s.get('cy', c)
    op = geom.op
    disc = to_pathops([ellipse_segs((c, cy, s['R'], s['R']))])
    ring_in = to_pathops([ellipse_segs((c, cy, s['R'] - s['ring'], s['R'] - s['pole']))])
    outer = to_pathops([stadium_segs(c, cy, s['mxo'], s['mh'], s['myo'], k=s.get('ko', KAPPA))])
    inner = to_pathops([stadium_segs(c, cy, s['mxi'], s.get('mhi', s['mh']), s['myi'], k=s.get('ki', KAPPA))])
    stubs = op(rect(0, s['e0'], c - s['xe'], s['e1']), rect(c + s['xe'], s['e0'], N, s['e1']), 'UNION')
    cres = op(op(ring_in, outer, 'DIFFERENCE'), stubs, 'DIFFERENCE')
    cres = op(cres, rect(0, cy - s['cut'], N, cy + s['cut']), 'INTERSECTION')
    lens = inner
    if s.get('lcut'):
        lens = op(lens, rect(0, cy - s['lcut'], N, cy + s['lcut']), 'INTERSECTION')
    holes = op(cres, lens, 'UNION')
    mark = op(disc, holes, 'DIFFERENCE')
    return geom.clean(mark, min_len=0.02, snap=lambda q: (round(q[0], 3), round(q[1], 3))), dict(
        disc=disc, ring_in=ring_in, outer=outer, inner=inner, stubs=stubs, cres=cres, lens=lens)


# ---------------------------------------------------------------- pixel-art cuts: binary masks (no anti-aliasing at all)
def coverage(path, N):
    """per-pixel area coverage (0..1) of a pathops path on an N x N grid"""
    cov = []
    for y in range(N):
        row = []
        for x in range(N):
            a = geom.op(path, rect(x, y, x + 1, y + 1), 'INTERSECTION')
            row.append(abs(a.area))
        cov.append(row)
    return cov


def mask_from_path(path, N, thr=0.5):
    return [[1 if v >= thr else 0 for v in row] for row in coverage(path, N)]


def mask_from_ascii(rows):
    return [[1 if ch in '#X' else 0 for ch in r] for r in rows]


def mask_ascii(m):
    return '\n'.join(''.join('#' if v else '.' for v in r) for r in m)


def mask_to_path(m):
    """union of horizontal runs -> rectilinear outline (every edge on whole pixels)"""
    acc = pathops.Path()
    for y, row in enumerate(m):
        x = 0; n = len(row)
        while x < n:
            if row[x]:
                x0 = x
                while x < n and row[x]: x += 1
                acc = geom.op(acc, rect(x0, y, x, y + 1), 'UNION')
            else:
                x += 1
    return geom.clean(pathops.simplify(acc, fix_winding=True), min_len=0.5)


def mask_defects(m):
    """pixel-art hygiene on a binary mask: 1-px notches (off pixel with >= 3 of 4 neighbours on),
    1-px spurs (on pixel with >= 3 of 4 neighbours off), diagonal-only contacts (2x2 checkerboards)"""
    N = len(m); H = len(m[0])
    g = lambda x, y: m[y][x] if 0 <= x < H and 0 <= y < N else 0
    notch, spur, diag = [], [], []
    for y in range(N):
        for x in range(H):
            nb = g(x - 1, y) + g(x + 1, y) + g(x, y - 1) + g(x, y + 1)
            if not m[y][x] and nb >= 3: notch.append((x, y))
            if m[y][x] and nb == 1:          # single-pixel bump on a mass (a 1-px line of length >= 2 is fine)
                for (u, v) in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if g(u, v) and g(u - 1, v) + g(u + 1, v) + g(u, v - 1) + g(u, v + 1) >= 3:
                        spur.append((x, y))
    for y in range(N - 1):
        for x in range(H - 1):
            a, b, c, d = g(x, y), g(x + 1, y), g(x, y + 1), g(x + 1, y + 1)
            if (a == d and b == c and a != b): diag.append((x, y))
    return dict(notch=notch, spur=spur, diag=diag)
