#!/usr/bin/env python3
"""VIEWPORT — parametric builder for the JAGA Global logo concept "Viewport".

Mark (unit space 0..64, y down): two viewport corners (top-left / bottom-right, outer corner rounded,
inner corner concentric) frame a reduced wire globe (ring + one meridian lens). Everything is fill-only,
coordinates baked (no transforms), <= 3 decimals. One <path> per shape so overlapping bands never cancel.

usage: python3 -I build.py            -> writes the deliverables into this folder
       python3 -I build.py --iter NAME [key=value ...]   -> writes variant files into iter/NAME/
"""
import json, math, os, subprocess, sys

HERE  = os.path.dirname(os.path.abspath(__file__))
TOOLS = 'source/werkzeuge'
FONTS = 'fonts'
MONO  = '/usr/share/fonts/truetype/jetbrains-mono'
sys.path.insert(0, TOOLS)
from shapes import ring, ellipse_ring, arc, bar, disc, _smooth_closed  # noqa

# ----------------------------------------------------------------------------- parameters
P = dict(
    box=64.0,        # side of the viewport box (mark height)
    t=6.0,           # stroke of the ring (1/10.7 of the mark height)
    tb=6.0,          # stroke of the brackets
    t2=4.5,          # stroke of meridian lens + equator (1/14.2 of the mark height, >= 1/16)
    a=24.0,          # bracket arm length (3/8 of the box)
    ro=9.0,          # outer corner radius of the brackets
    Rout=22.0,       # outer radius of the globe ring (diameter 44 = 11/16 of the box)
    lens=0.40,       # lens rx as fraction of ring centreline radius
    tilt=0.0,        # axial tilt of the meridian lens in degrees (positive: top leans right)
    globe='cross',   # cross (ring + meridian lens + equator) | lens | ticks | solid  (exploration variants)
    # lockup
    cap_ratio=1.60,  # mark height / cap height of the wordmark
    gap_ratio=0.70,  # gap mark->wordmark / cap height
    weight=700,
    stack_ratio=2.7, # stacked: mark height / cap height
    stack_gap=1.0,   # stacked: gap mark->wordmark / cap height
    sub_gap=0.85,    # stacked: gap wordmark->subline / cap height
    tracking=0.28,
    margin=0.04,     # viewBox margin as fraction of artwork height
)
COL = dict(bg='#060606', white='#f2f4f7', silver='#c9ced6', silver_dark='#6f7783', black='#060606',
           grad=['#8d95a1', '#f0f2f6', '#c9ced6', '#7a828e'])

# ----------------------------------------------------------------------------- helpers
def f(v):
    s = f"{v:.3f}".rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

def bracket(t, a, ro, T):
    """L-shaped viewport corner at the origin (arms along +x and +y), outer radius ro, inner radius ro-t.
    T maps unit points to final points (must be orientation preserving: translation / 180deg rotation)."""
    ri = max(ro - t, 0.0)
    def M(x, y): X, Y = T(x, y); return f"{f(X)} {f(Y)}"
    d  = f"M{M(a, 0)}L{M(ro, 0)}A{f(ro)} {f(ro)} 0 0 0 {M(0, ro)}L{M(0, a)}L{M(t, a)}L{M(t, ro)}"
    if ri > 0: d += f"A{f(ri)} {f(ri)} 0 0 1 {M(ro, t)}"
    else:      d += f"L{M(t, t)}"
    d += f"L{M(a, t)}Z"
    return d

def lens_ring(cx, cy, rx, ry, w, tilt_deg, n=96):
    """Constant-width band around an ellipse rotated by tilt_deg (clockwise on screen), baked coordinates."""
    ca, sa = math.cos(math.radians(tilt_deg)), math.sin(math.radians(tilt_deg))
    outer = []; inner = []
    for i in range(n):
        t = 2*math.pi*i/n
        x = rx*math.cos(t); y = ry*math.sin(t)
        nx = x/(rx*rx); ny = y/(ry*ry); nl = math.hypot(nx, ny); nx /= nl; ny /= nl
        for lst, sgn in ((outer, 1), (inner, -1)):
            px = x + sgn*nx*w/2; py = y + sgn*ny*w/2
            lst.append((cx + px*ca - py*sa, cy + px*sa + py*ca))
    inner.reverse()
    return _smooth_closed(outer) + _smooth_closed(inner)

def mark_shapes(p=P, ox=0.0, oy=0.0, s=1.0):
    """Return list of d strings for the mark, scaled by s and offset by (ox,oy)."""
    b = p['box']; t = p['t']*s; tb = p['tb']*s; a = p['a']*s; ro = p['ro']*s; B = b*s
    c = B/2
    TL = lambda x, y: (ox + x, oy + y)
    BR = lambda x, y: (ox + B - x, oy + B - y)
    paths = [bracket(tb, a, ro, TL), bracket(tb, a, ro, BR)]
    Rout = p['Rout']*s; R = Rout - t/2
    paths.append(ring(ox + c, oy + c, R, t))
    t2 = p['t2']*s
    rx = R*p['lens']; ry = R
    g = p['globe']
    if g == 'solid':
        paths.pop()  # replace ring by a segmented disc: disc minus lens gap minus equator gap
        paths += solid_globe(ox + c, oy + c, Rout, rx, t2)
        return paths
    paths.append(lens_ring(ox + c, oy + c, rx, ry, t2, p['tilt']))
    if g == 'cross':
        Ri = R - t/2
        paths.append(bar(ox + c - Ri, oy + c - t2/2, 2*Ri, t2))
    elif g == 'ticks':
        Ri = R - t/2 + 0.5*s; lo = rx + t2/2 - 0.5*s   # overlap slightly into ring / lens so no hairline gaps
        paths.append(bar(ox + c - Ri, oy + c - t2/2, Ri - lo, t2))
        paths.append(bar(ox + c + lo, oy + c - t2/2, Ri - lo, t2))
    return paths

def solid_globe(cx, cy, Ro, rx, gap, n=64):
    """Disc of radius Ro cut by a lens-shaped gap (half-width rx, full height) and an equator gap -> 4 pieces."""
    import math as _m
    def lens_x(y, sign):   # x of the lens centreline at height y (ellipse rx, ry=Ro)
        v = 1 - (y/Ro)**2
        return sign*rx*_m.sqrt(max(v, 0))
    pieces = []
    h = gap/2
    # right & left lunes: between lens outer edge (offset +gap/2 roughly) and the disc, above/below equator
    for sign in (1, -1):
        for top in (1, -1):
            pts = []
            # along the disc edge from equator gap to pole region
            a0 = _m.asin(h/Ro)
            # points on circle from angle a0 to near the pole
            for i in range(n+1):
                a = a0 + (_m.pi/2 - a0)*i/n
                pts.append((cx + sign*Ro*_m.cos(a), cy - top*Ro*_m.sin(a)))
            # back along the lens outer edge from pole to equator
            for i in range(n+1):
                y = Ro*(1 - i/n)
                if y < h: y = h
                x = lens_x(y, sign) + sign*h
                pts.append((cx + x, cy - top*y))
            d = 'M' + 'L'.join(f"{f(x)} {f(y)}" for x, y in pts) + 'Z'
            pieces.append(d)
    # top & bottom lens halves: inside lens, outside equator gap
    for top in (1, -1):
        pts = []
        for i in range(n+1):
            y = h + (Ro - h)*i/n
            x = lens_x(y, 1) - h
            if x < 0: x = 0
            pts.append((cx + x, cy - top*y))
        for i in range(n+1):
            y = Ro - (Ro - h)*i/n
            x = lens_x(y, -1) + h
            if x > 0: x = 0
            pts.append((cx + x, cy - top*y))
        d = 'M' + 'L'.join(f"{f(x)} {f(y)}" for x, y in pts) + 'Z'
        pieces.append(d)
    return pieces

def textpath(text, size, tracking, weight, x=0.0, y=0.0, font=None):
    font = font or f"{FONTS}/InterTight-{weight}.ttf"
    out = subprocess.run([sys.executable, '-I', f"{TOOLS}/textpath.py", '--text', text, '--font', font,
                          '--size', f(size), '--tracking', str(tracking), '--kern', '--x', f(x), '--y', f(y)],
                         check=True, capture_output=True, text=True).stdout
    o = json.loads(out)
    o['d'] = round_d(o['d'])
    return o

def round_d(d):
    """Round every number in a path string to <= 3 decimals."""
    import re
    return re.sub(r'-?\d+\.\d+', lambda m: f(float(m.group(0))), d)

def svg(vb, body, defs=''):
    x, y, w, h = vb
    d = f"<defs>{defs}</defs>" if defs else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f(x)} {f(y)} {f(w)} {f(h)}">{d}{body}</svg>\n')

def grad_def(gid, x1, y1, x2, y2):
    g = COL['grad']
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}">'
            f'<stop offset="0" stop-color="{g[0]}"/><stop offset="0.38" stop-color="{g[1]}"/>'
            f'<stop offset="0.62" stop-color="{g[2]}"/><stop offset="1" stop-color="{g[3]}"/></linearGradient>')

def paths_el(ds, fill):
    return f'<g fill="{fill}">' + ''.join(f'<path d="{d}"/>' for d in ds) + '</g>'

# ----------------------------------------------------------------------------- documents
def mark_svg(p, fill, gradient=False):
    b = p['box']; m = b*p['margin']
    defs = ''
    if gradient:
        defs = grad_def('ag', 0, 0, b, b); fill = 'url(#ag)'
    return svg((-m, -m, b + 2*m, b + 2*m), paths_el(mark_shapes(p), fill), defs)

def app_icon_svg(p, size=64.0, inset=0.22, rx_frac=14/64):
    """Square app icon: black rounded square, mark inset."""
    s = size*(1 - 2*inset)/p['box']; o = size*inset
    body = f'<path d="{bar(0, 0, size, size, size*rx_frac)}" fill="{COL["bg"]}"/>' + \
           paths_el(mark_shapes(p, o, o, s), COL['silver'])
    return svg((0, 0, size, size), body)

def lockup(p, dark=True, gradient=False):
    b = p['box']; cap_target = b/p['cap_ratio']
    probe = textpath('JAGA GLOBAL', 100, p['tracking'], p['weight'])
    size = 100*cap_target/probe['capHeight']
    cap = probe['capHeight']*size/100
    gap = cap*p['gap_ratio']
    x0 = b + gap; base = b/2 + cap/2
    full = textpath('JAGA GLOBAL', size, p['tracking'], p['weight'], x0, base)
    gx = next(g['x'] for g in full['glyphs'][4:] if g['char'] == 'G')
    w1 = textpath('JAGA', size, p['tracking'], p['weight'], x0, base)
    w2 = textpath('GLOBAL', size, p['tracking'], p['weight'], gx, base)
    xr = x0 + full['width']
    m = b*p['margin']
    if dark:
        c_mark, c1, c2 = COL['silver'], COL['white'], COL['silver']
    else:
        c_mark, c1, c2 = COL['black'], COL['black'], COL['silver_dark']
    defs = ''
    if gradient:
        defs = grad_def('ag', 0, 0, b, b); c_mark = 'url(#ag)'
    body = paths_el(mark_shapes(p), c_mark) + f'<path d="{w1["d"]}" fill="{c1}"/><path d="{w2["d"]}" fill="{c2}"/>'
    return svg((-m, -m, xr + 2*m, b + 2*m), body, defs), dict(size=size, cap=cap, gap=gap, width=xr)

def stacked(p, dark=True, sub='WEBDESIGN · NORDHORN'):
    """Centred: mark on top, wordmark below, small mono sub-line."""
    b = p['box']
    cap_target = b/p['stack_ratio']
    probe = textpath('JAGA GLOBAL', 100, p['tracking'], p['weight'])
    size = 100*cap_target/probe['capHeight']; cap = probe['capHeight']*size/100
    full = textpath('JAGA GLOBAL', size, p['tracking'], p['weight'], 0, 0)
    W = full['width']
    mx = (W - b)/2
    base = b + cap*p['stack_gap'] + cap
    full = textpath('JAGA GLOBAL', size, p['tracking'], p['weight'], 0, base)
    gx = next(g['x'] for g in full['glyphs'][4:] if g['char'] == 'G')
    w1 = textpath('JAGA', size, p['tracking'], p['weight'], 0, base)
    w2 = textpath('GLOBAL', size, p['tracking'], p['weight'], gx, base)
    # sub line in JetBrains Mono, 11px/.16em feel: cap ~ 0.42 of main cap
    sub_size = cap*0.42/0.73
    probe2 = textpath(sub, sub_size, 0.16, 0, 0, 0, font=f"{MONO}/JetBrainsMono-Medium.ttf")
    sx = (W - probe2['width'])/2; sbase = base + cap*p['sub_gap'] + probe2['capHeight']
    subp = textpath(sub, sub_size, 0.16, 0, sx, sbase, font=f"{MONO}/JetBrainsMono-Medium.ttf")
    if dark:
        c_mark, c1, c2, c3 = COL['silver'], COL['white'], COL['silver'], '#9ca2ab'
    else:
        c_mark, c1, c2, c3 = COL['black'], COL['black'], COL['silver_dark'], COL['silver_dark']
    m = b*p['margin']
    H = sbase
    body = paths_el(mark_shapes(p, mx, 0), c_mark) + \
           f'<path d="{w1["d"]}" fill="{c1}"/><path d="{w2["d"]}" fill="{c2}"/><path d="{subp["d"]}" fill="{c3}"/>'
    return svg((-m, -m, W + 2*m, H + 2*m), body)

def write(path, s):
    with open(path, 'w', encoding='utf-8') as fh: fh.write(s)

def build(outdir, p):
    os.makedirs(outdir, exist_ok=True)
    write(f"{outdir}/mark.svg", mark_svg(p, COL['silver']))
    write(f"{outdir}/mark-light.svg", mark_svg(p, COL['black']))
    write(f"{outdir}/mark-silver.svg", mark_svg(p, COL['silver'], gradient=True))
    write(f"{outdir}/app-icon.svg", app_icon_svg(p))
    s, info = lockup(p, True);  write(f"{outdir}/logo-dark.svg", s)
    s, _ = lockup(p, False);    write(f"{outdir}/logo-light.svg", s)
    s, _ = lockup(p, True, gradient=True); write(f"{outdir}/logo-dark-silver.svg", s)
    write(f"{outdir}/stacked-dark.svg", stacked(p, True))
    write(f"{outdir}/stacked-light.svg", stacked(p, False))
    with open(f"{outdir}/params.json", 'w') as fh: json.dump(dict(p, lockup=info), fh, indent=1)
    print(json.dumps(info))

if __name__ == '__main__':
    args = sys.argv[1:]
    p = dict(P)
    out = HERE
    if args and args[0] == '--iter':
        out = f"{HERE}/iter/{args[1]}"; args = args[2:]
    for kv in args:
        k, v = kv.split('='); p[k] = type(P[k])(v)
    build(out, p)
