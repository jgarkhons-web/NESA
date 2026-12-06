#!/usr/bin/env python3
"""J-ORBIT — parametric logo builder for the JAGA Global mark.

Geometry (unit space: J height = 100, stem centreline x = 0, J top y = 0, y grows downwards):
  * J   = vertical stem (width P.s) + semicircular bowl (centreline radius P.rb) ending in a horizontal
          terminal cut `P.dterm` below the bowl centre (as in Inter Tight), top cut flat.
  * Orbit = constant-width elliptic band (rx, ry, width w, rotation phi) centred on the stem axis at y = yc.
  * Interlock: the near (lower) half of the orbit passes IN FRONT of the stem → the stem is cut with a
    parallel gap g around the band; the far (upper) half passes BEHIND the stem → the band is cut with a
    vertical gap g on either side of the stem.
Everything is emitted as fill-only paths (no strokes, no transforms); coordinates baked, ≤ 3 decimals.

usage: python3 -I build.py [variant] [--out DIR]
"""
import math, json, os, re, subprocess, sys, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = 'source/werkzeuge'
FONTS = 'fonts'
sys.path.insert(0, TOOLS)
from shapes import arc as sh_arc, bar as sh_bar  # noqa: F401  (kept available for variants)

# ----------------------------------------------------------------------------- numbers / path helpers
def f(v):
    s = f"{v:.3f}".rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

def P(x, y):
    return f"{f(x)} {f(y)}"

def catmull_open(pts):
    """Open Catmull-Rom spline through pts → cubic bezier segments (string without the initial M)."""
    n = len(pts)
    if n < 2:
        return ''
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = ''
    for i in range(1, n):
        p0, p1, p2, p3 = ext[i-1], ext[i], ext[i+1], ext[i+2]
        b1 = (p1[0] + (p2[0]-p0[0])/6, p1[1] + (p2[1]-p0[1])/6)
        b2 = (p2[0] - (p3[0]-p1[0])/6, p2[1] - (p3[1]-p1[1])/6)
        out += f"C{P(*b1)} {P(*b2)} {P(*p2)}"
    return out

# ----------------------------------------------------------------------------- ellipse band geometry
class Orbit:
    """Ellipse centred (cx,cy), semi-axes rx, ry, rotated by phi degrees (clockwise on screen).
    Parameter t in degrees: 0 = right vertex, 90 = bottom (near side), 180 = left, 270 = top (far side)."""
    def __init__(self, cx, cy, rx, ry, w, phi=0.0):
        self.cx, self.cy, self.rx, self.ry, self.w, self.phi = cx, cy, rx, ry, w, phi

    def pt(self, t, off=0.0):
        """Point on the parallel offset curve at parameter t; off>0 = outward."""
        a = math.radians(t)
        x = self.rx*math.cos(a); y = self.ry*math.sin(a)
        nx = x/(self.rx**2); ny = y/(self.ry**2); nl = math.hypot(nx, ny); nx /= nl; ny /= nl
        px = x + nx*off; py = y + ny*off
        c = math.cos(math.radians(self.phi)); s = math.sin(math.radians(self.phi))
        return (self.cx + px*c - py*s, self.cy + px*s + py*c)

    def solve_x(self, xt, off, t_lo, t_hi):
        """Find t in [t_lo,t_hi] with pt(t,off).x == xt (x monotonic on that bracket)."""
        lo, hi = t_lo, t_hi
        flo = self.pt(lo, off)[0] - xt
        for _ in range(80):
            mid = (lo+hi)/2
            fm = self.pt(mid, off)[0] - xt
            if (fm < 0) == (flo < 0):
                lo, flo = mid, fm
            else:
                hi = mid
        return (lo+hi)/2

    def samples(self, t0, t1, off, step=4.0):
        n = max(2, int(abs(t1-t0)/step) + 1)
        return [self.pt(t0 + (t1-t0)*i/n, off) for i in range(n+1)]

    def band_path(self, t0, t1, off_in, off_out):
        """Closed band between two offsets from parameter t0→t1 (any direction), butt ends."""
        outer = self.samples(t0, t1, off_out)
        inner = self.samples(t1, t0, off_in)
        return f"M{P(*outer[0])}" + catmull_open(outer) + f"L{P(*inner[0])}" + catmull_open(inner) + "Z"

    def band_vcut(self, xa, xb, off_in, off_out, lo, hi):
        """Band piece between vertical lines x=xa (start) and x=xb (end), going clockwise
        (increasing t) from the first cut to the second; lo/hi bracket the parameter search."""
        to0 = self.solve_x(xa, off_out, lo, hi); to1 = self.solve_x(xb, off_out, lo, hi)
        ti0 = self.solve_x(xa, off_in, lo, hi);  ti1 = self.solve_x(xb, off_in, lo, hi)
        return to0, to1, ti0, ti1

# ----------------------------------------------------------------------------- the mark
class Params:
    s = 21.0        # stem width
    rb = 25.0       # bowl centreline radius  (outer radius = rb + s/2 = 35.5, counter = 29)
    dterm = 2.0     # terminal cut this far below the bowl centre (Inter Tight detail)
    rx = 44.0       # orbit semi-axis (horizontal)
    ry = 13.0       # orbit semi-axis (vertical)
    w = 9.0         # orbit band width
    phi = 0.0       # orbit tilt in degrees (clockwise positive)
    yc = 42.5       # orbit centre height (J top = 0, J bottom = 100)
    g = 7.0         # interlock gap
    near = 'top'    # which half of the orbit passes in front of the stem: 'top' or 'bottom'
    overshoot = 1.2 # round bowl overshoots the flat top's height by this much (optical)
    top_ext = 0.0   # extra stem above y=0 (keep 0: J height is the reference)

def mark_paths(p, S=1.0, ox=0.0, oy=0.0):
    """Return dict of path strings for the mark, scaled by S and translated by (ox,oy)."""
    T = lambda x, y: (ox + x*S, oy + y*S)   # noqa: E731
    s, rb, w, g = p.s*S, p.rb*S, p.w*S, p.g*S
    Ro, Ri = rb + s/2, rb - s/2
    yb = oy + (100.0 + p.overshoot - (p.rb + p.s/2))*S   # bowl centre y (bottom = 100 + overshoot)
    cxb = ox - rb                                  # bowl centre x
    top = oy - p.top_ext*S
    orb = Orbit(ox, oy + p.yc*S, p.rx*S, p.ry*S, w, p.phi)
    hw = s/2

    # --- which arc is in front of the stem
    xo = hw + g
    if p.near == 'bottom':
        stem_t, gap_t = (20, 160), (200, 340)
        gap_from, gap_to = ox + xo, ox - xo
        off_hi, off_lo = -(w/2 + g), +(w/2 + g)   # dilated band edge nearer the top / nearer the bottom
    else:
        stem_t, gap_t = (200, 340), (20, 160)
        gap_from, gap_to = ox - xo, ox + xo
        off_hi, off_lo = +(w/2 + g), -(w/2 + g)

    # --- orbit band: one piece, clockwise from one side of the far-arc gap round to the other
    to0, to1, ti0, ti1 = orb.band_vcut(gap_from, gap_to, -w/2, w/2, *gap_t)
    outer = orb.samples(to0, to1 + 360, w/2, 3.0)
    inner = orb.samples(ti1 + 360, ti0, -w/2, 3.0)
    d_orbit = f"M{P(*outer[0])}" + catmull_open(outer) + f"L{P(*inner[0])}" + catmull_open(inner) + "Z"

    # --- stem gap where the near arc crosses the stem
    def cut_curve(off, x_from, x_to, n=8):
        pts = []
        for i in range(n+1):
            x = x_from + (x_to-x_from)*i/n
            t = orb.solve_x(x, off, *stem_t)
            pts.append(orb.pt(t, off))
        return pts
    upper_edge = cut_curve(off_hi, ox + hw, ox - hw)    # right→left
    lower_edge = cut_curve(off_lo, ox - hw, ox + hw)    # left→right

    # --- J upper stem piece
    d_up = (f"M{P(ox-hw, top)}L{P(ox+hw, top)}L{P(*upper_edge[0])}" + catmull_open(upper_edge) + "Z")

    # --- J lower piece: stem remainder + bowl + terminal (one closed path)
    tho = 180 - math.degrees(math.asin(p.dterm*S / Ro))
    thi = 180 - math.degrees(math.asin(p.dterm*S / Ri))
    po = (cxb + Ro*math.cos(math.radians(tho)), yb + Ro*math.sin(math.radians(tho)))
    pi_ = (cxb + Ri*math.cos(math.radians(thi)), yb + Ri*math.sin(math.radians(thi)))
    d_low = (f"M{P(*lower_edge[0])}" + catmull_open(lower_edge) +
             f"L{P(ox+hw, yb)}A{f(Ro)} {f(Ro)} 0 0 1 {P(*po)}L{P(*pi_)}"
             f"A{f(Ri)} {f(Ri)} 0 0 0 {P(ox-hw, yb)}Z")

    # bounds
    xs = [ox - rb - Ro, ox + hw]; ys = [top, yb + Ro]
    for t in range(0, 360, 2):
        x, y = orb.pt(t, w/2); xs.append(x); ys.append(y)
    bounds = (min(xs), min(ys), max(xs), max(ys))
    return {'orbit': d_orbit, 'j_up': d_up, 'j_low': d_low, 'bounds': bounds,
            'stem_cut': (upper_edge[0][1], lower_edge[0][1]), 'orbit_y': oy + p.yc*S}

# ----------------------------------------------------------------------------- wordmark
def round_d(d):
    """Round every number in an SVG path string to ≤ 3 decimals."""
    return re.sub(r'-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?', lambda m: f(float(m.group())), d)

def wordmark(text, weight, size, tracking, x=0.0, y=0.0):
    out = subprocess.run([sys.executable, '-I', f'{TOOLS}/textpath.py', '--text', text, '--font',
                          f'{FONTS}/InterTight-{weight}.ttf', '--size', str(size), '--tracking', str(tracking),
                          '--kern', '--x', str(x), '--y', str(y)], capture_output=True, text=True, check=True)
    j = json.loads(out.stdout); j['d'] = round_d(j['d'])
    return j

def word_paths(text_a, text_b, weight, size, tracking, x, y):
    """Two words set as one run (consistent tracking); returns (d_a, d_b, total_width, cap)."""
    full = wordmark(f"{text_a} {text_b}", weight, size, tracking, x, y)
    # position of word b = x of its first glyph
    gb = full['glyphs'][len(text_a)+1]['x']
    a = wordmark(text_a, weight, size, tracking, x, y)
    b = wordmark(text_b, weight, size, tracking, gb, y)
    return a['d'], b['d'], full['width'], full['capHeight']

# ----------------------------------------------------------------------------- svg assembly
GRAD = ('<linearGradient id="silver" x1="0" y1="0.42" x2="1" y2="0.58">'
        '<stop offset="0" stop-color="#8d95a1"/><stop offset="0.38" stop-color="#f0f2f6"/>'
        '<stop offset="0.62" stop-color="#c9ced6"/><stop offset="1" stop-color="#7a828e"/></linearGradient>')

def svg(vb, body, defs=''):
    x, y, w, h = vb
    d = f'<defs>{defs}</defs>' if defs else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f(x)} {f(y)} {f(w)} {f(h)}">{d}{body}</svg>\n')

def pad_box(b, frac=0.04):
    x0, y0, x1, y1 = b; h = y1 - y0; pd = h*frac
    return (x0-pd, y0-pd, (x1-x0)+2*pd, h+2*pd)

def mark_svg(p, fill_j, fill_orbit, gradient=False):
    m = mark_paths(p, 1.0, 0.0, 0.0)
    fj = 'url(#silver)' if gradient else fill_j
    fo = 'url(#silver)' if gradient else fill_orbit
    body = (f'<path d="{m["orbit"]}" fill="{fo}"/>'
            f'<path d="{m["j_up"]}" fill="{fj}"/><path d="{m["j_low"]}" fill="{fj}"/>')
    return svg(pad_box(m['bounds']), body, GRAD if gradient else '')

def lockup_svg(p, fill_j, fill_orbit, fill_a, fill_b, k_mark=1.3, gap_k=0.8, weight=700, tracking=0.26,
               cap=100.0, gradient=False):
    """Horizontal lockup. cap = wordmark cap height in user units."""
    probe = wordmark('H', weight, 100, 0)
    size = cap * 100 / probe['capHeight']
    S = k_mark*cap/100.0                      # mark scale
    m0 = mark_paths(p, S, 0, 0)
    bx0, by0, bx1, by1 = m0['bounds']
    # place mark with its left edge at 0, its vertical centre at y=0 → cap centre at 0
    ox = -bx0; oy = -(by0+by1)/2
    m = mark_paths(p, S, ox, oy)
    bx0, by0, bx1, by1 = m['bounds']
    wx = bx1 + gap_k*cap
    base = cap/2
    da, db, ww, capm = word_paths('JAGA', 'GLOBAL', weight, size, tracking, wx, base)
    fj = 'url(#silver)' if gradient else fill_j
    fo = 'url(#silver)' if gradient else fill_orbit
    body = (f'<path d="{m["orbit"]}" fill="{fo}"/>'
            f'<path d="{m["j_up"]}" fill="{fj}"/><path d="{m["j_low"]}" fill="{fj}"/>'
            f'<path d="{da}" fill="{fill_a}"/><path d="{db}" fill="{fill_b}"/>')
    bounds = (min(bx0, 0), min(by0, base-capm), wx+ww, max(by1, base))
    return svg(pad_box(bounds), body, GRAD if gradient else '')

def stacked_svg(p, fill_j, fill_orbit, fill_a, fill_b, fill_sub, k_mark=2.2, weight=700, tracking=0.26,
                cap=100.0, gradient=False, sub=True):
    probe = wordmark('H', weight, 100, 0)
    size = cap*100/probe['capHeight']
    S = k_mark*cap/100.0
    m0 = mark_paths(p, S, 0, 0)
    bx0, by0, bx1, by1 = m0['bounds']
    ox = -(bx0+bx1)/2; oy = -by0
    m = mark_paths(p, S, ox, oy)
    bx0, by0, bx1, by1 = m['bounds']
    base = by1 + 0.9*cap + cap
    full = wordmark('JAGA GLOBAL', weight, size, tracking, 0, base)
    ww = full['width']
    da, db, _, _ = word_paths('JAGA', 'GLOBAL', weight, size, tracking, -ww/2, base)
    body = (f'<path d="{m["orbit"]}" fill="{"url(#silver)" if gradient else fill_orbit}"/>'
            f'<path d="{m["j_up"]}" fill="{"url(#silver)" if gradient else fill_j}"/>'
            f'<path d="{m["j_low"]}" fill="{"url(#silver)" if gradient else fill_j}"/>'
            f'<path d="{da}" fill="{fill_a}"/><path d="{db}" fill="{fill_b}"/>')
    ymax = base
    if sub:
        # JetBrains Mono label, 11px/.16em tracking proportion → cap ≈ 0.42 of wordmark cap
        mono = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'
        out = subprocess.run([sys.executable, '-I', f'{TOOLS}/textpath.py', '--text', 'WEBDESIGN · NORDHORN',
                              '--font', mono, '--size', str(cap*0.6), '--tracking', '0.16', '--x', '0', '--y', '0'],
                             capture_output=True, text=True, check=True)
        sj = json.loads(out.stdout)
        sb = base + 1.1*cap
        out = subprocess.run([sys.executable, '-I', f'{TOOLS}/textpath.py', '--text', 'WEBDESIGN · NORDHORN',
                              '--font', mono, '--size', str(cap*0.6), '--tracking', '0.16',
                              '--x', str(-sj['width']/2), '--y', str(sb)], capture_output=True, text=True, check=True)
        sj = json.loads(out.stdout)
        body += f'<path d="{round_d(sj["d"])}" fill="{fill_sub}"/>'
        ymax = sb
    bounds = (min(bx0, -ww/2), by0, max(bx1, ww/2), ymax)
    return svg(pad_box(bounds), body, GRAD if gradient else '')

# ----------------------------------------------------------------------------- variants
def variant(name='final'):
    """Final parameters (unit space H = 100). Alternatives kept for the record."""
    p = Params()
    p.s, p.rb, p.dterm = 21.0, 22.0, 2.5           # J: stem .21 H, outer bowl radius .325 H, counter .23 H
    p.w, p.g, p.ry, p.yc = 10.0, 7.0, 12.0, 47.5   # orbit band .10 H, gaps .07 H, ry/rx ≈ .24
    p.rx = 2*p.rb + p.s/2 - p.w/2                  # = 49.5 → orbit edge flush with the hook's outer edge
    if name == 'M':
        p.w, p.yc = 9.5, 48.0; p.rx = 2*p.rb + p.s/2 - p.w/2
    elif name == 'N':
        p.w, p.yc = 10.5, 47.0; p.rx = 2*p.rb + p.s/2 - p.w/2
    return p

def write(path, content):
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(content)

def build_set(p, out, gradient_lockup=True, weight=700, tracking=0.26, k=1.45, gap_k=0.8):
    """Deliverables. Dark lockups carry the silver gradient on the mark; mark.svg itself is flat #c9ced6."""
    os.makedirs(out, exist_ok=True)
    SIL, WHITE, BLK, MUTED = '#c9ced6', '#f2f4f7', '#060606', '#9ca2ab'
    write(f'{out}/mark.svg', mark_svg(p, SIL, SIL))
    write(f'{out}/mark-light.svg', mark_svg(p, BLK, BLK))
    write(f'{out}/logo-dark.svg', lockup_svg(p, SIL, SIL, WHITE, SIL, k_mark=k, gap_k=gap_k, weight=weight,
                                             tracking=tracking, gradient=gradient_lockup))
    write(f'{out}/logo-dark-flat.svg', lockup_svg(p, SIL, SIL, WHITE, SIL, k_mark=k, gap_k=gap_k, weight=weight,
                                                  tracking=tracking, gradient=False))
    write(f'{out}/logo-light.svg', lockup_svg(p, BLK, BLK, BLK, BLK, k_mark=k, gap_k=gap_k, weight=weight,
                                              tracking=tracking))
    write(f'{out}/stacked-dark.svg', stacked_svg(p, SIL, SIL, WHITE, SIL, MUTED, weight=weight, tracking=tracking,
                                                 gradient=gradient_lockup))

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('variant', nargs='?', default='final')
    ap.add_argument('--out', default=HERE)
    ap.add_argument('--weight', type=int, default=700)
    ap.add_argument('--tracking', type=float, default=0.26)
    ap.add_argument('--k', type=float, default=1.45, help='mark height / cap height')
    ap.add_argument('--gap', type=float, default=0.8, help='mark→wordmark gap / cap height')
    ap.add_argument('--flat', action='store_true', help='no gradient anywhere')
    a = ap.parse_args()
    build_set(variant(a.variant), a.out, gradient_lockup=not a.flat, weight=a.weight, tracking=a.tracking, k=a.k, gap_k=a.gap)
    print('built', a.variant, '→', a.out)
