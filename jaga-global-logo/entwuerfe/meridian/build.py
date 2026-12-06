#!/usr/bin/env python3
"""MERIDIAN - parametric build of the JAGA Global logo concept.

    python3 -I build.py            -> writes the deliverables into this folder
    python3 -I build.py --variants -> writes work/variant-*.svg for side-by-side comparison

Everything is fill-only: paths come from shapes.py (ring/ellipse offsets/bars) and
textpath.py (Inter Tight outlines). No strokes, no transforms, no text.
"""
import sys, os, re, json, math, subprocess

HERE  = os.path.dirname(os.path.abspath(__file__))
SP    = '.'
TOOLS = SP + '/tools'
sys.path.insert(0, TOOLS)
from shapes import disc, ellipse, ring, ellipse_ring, arc, bar, _f  # noqa: E402

FONT_DISPLAY = SP + '/fonts/ttf/InterTight-700.ttf'
FONT_MONO    = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'

# ------------------------------------------------------------------ colours
C = dict(white='#f2f4f7', silver='#c9ced6', black='#060606', steel='#6f7783', muted='#9ca2ab')

# ------------------------------------------------------------------ mark parameters (unit system: mark height H = 64)
M = dict(
    H=64.0,            # outer diameter of the ring = mark height
    ring_side=8.0,     # ring thickness at 3/9 o'clock
    ring_pole=7.0,     # ring thickness at 12/6 o'clock (typographic stress, like the O of Inter Tight)
    mer_rx=9.8,        # meridian centreline half-width  (rx / R ~ 0.37 -> a meridian ~22 deg off the limb)
    mer_w=4.8,         # meridian band thickness
    mer_overlap=2.4,   # how far the meridian's outer edge runs into the ring at the poles (clean landing)
    eq_w=4.3,          # equator thickness (horizontal strokes read heavier -> slightly thinner than meridian)
    gap=4.0,           # knock-out clearance where one line passes behind another (>= H/16 = 4)
    variant='depth',   # closed | depth | depth-dash | eqfront | 3d | axis | half
)

# ------------------------------------------------------------------ helpers
def _smooth_open(pts, with_move=True):
    """Open Catmull-Rom spline through pts -> cubic bezier commands."""
    n = len(pts)
    d = f"M{_f(pts[0][0])} {_f(pts[0][1])}" if with_move else ''
    for i in range(n - 1):
        p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, n - 1)]
        b1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        b2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{_f(b1[0])} {_f(b1[1])} {_f(b2[0])} {_f(b2[1])} {_f(p2[0])} {_f(p2[1])}"
    return d

def ellipse_band(cx, cy, rx, ry, w, t0, t1):
    """Constant-thickness band along an ellipse between parametric angles t0..t1 (deg, SVG orientation), butt ends."""
    steps = max(10, int(abs(t1 - t0) / 4))
    outer = []; inner = []
    for i in range(steps + 1):
        t = math.radians(t0 + (t1 - t0) * i / steps)
        x = rx * math.cos(t); y = ry * math.sin(t)
        nx = x / (rx * rx); ny = y / (ry * ry); nl = math.hypot(nx, ny); nx /= nl; ny /= nl
        outer.append((cx + x + nx * w / 2, cy + y + ny * w / 2))
        inner.append((cx + x - nx * w / 2, cy + y - ny * w / 2))
    inner.reverse()
    d = _smooth_open(outer)
    d += f"L{_f(inner[0][0])} {_f(inner[0][1])}"
    d += _smooth_open(inner, with_move=False)
    return d + "Z"

def stressed_ring(cx, cy, ro, w_side, w_pole):
    """Ring with a circular outside and an elliptical counter -> thicker at the sides (optical stress)."""
    return disc(cx, cy, ro, 0) + ellipse(cx, cy, ro - w_side, ro - w_pole, 1)

def round_d(d):
    return re.sub(r'-?\d+\.\d+', lambda m: _f(float(m.group(0))), d)

# ------------------------------------------------------------------ the mark
def mark_paths(cx, cy, h, p=M):
    """Return a list of path 'd' strings for the mark, scaled so its outer diameter is h, centred at cx, cy."""
    s = h / p['H']
    R  = p['H'] / 2 * s
    ws = p['ring_side'] * s; wp = p['ring_pole'] * s
    ri_side = R - ws; ri_pole = R - wp
    mw = p['mer_w'] * s; mrx = p['mer_rx'] * s
    mry = ri_pole + p['mer_overlap'] * s - mw / 2          # outer edge of the meridian lands inside the ring
    ew = p['eq_w'] * s; g = p['gap'] * s
    v = p['variant']
    out = []
    ext = ws * 0.6                                         # equator runs into the ring material (no hairline seams)

    def hbar(x0, x1):
        return bar(cx + x0, cy - ew / 2, x1 - x0, ew)

    # ring
    if v == 'axis':
        a = math.degrees(math.asin((ew / 2 + g) / ri_side))
        rc = R - ws / 2
        out.append(arc(cx, cy, rc, ws, a, 180 - a, 'butt'))
        out.append(arc(cx, cy, rc, ws, 180 + a, 360 - a, 'butt'))
    else:
        out.append(stressed_ring(cx, cy, R, ws, wp))

    # meridian + equator
    xo = mrx + mw / 2      # outer x of the meridian band at the equator
    xi = mrx - mw / 2      # inner x
    if v in ('closed',):
        out.append(ellipse_ring(cx, cy, mrx, mry, mw))
        out.append(hbar(-ri_side - ext, ri_side + ext))
    elif v in ('depth', 'depth-dash'):
        out.append(ellipse_ring(cx, cy, mrx, mry, mw))
        out.append(hbar(-ri_side - ext, -(xo + g)))
        out.append(hbar(xo + g, ri_side + ext))
        if v == 'depth-dash':
            out.append(hbar(-(xi - g), xi - g))
    elif v == 'eqfront':
        t = math.degrees(math.asin((ew / 2 + g) / mry))
        out.append(ellipse_band(cx, cy, mrx, mry, mw, t, 180 - t))
        out.append(ellipse_band(cx, cy, mrx, mry, mw, 180 + t, 360 - t))
        out.append(hbar(-ri_side - ext, ri_side + ext))
    elif v == '3d':
        # left half of the meridian is in front (equator broken), right half behind (meridian broken)
        t = math.degrees(math.asin((ew / 2 + g) / mry))
        out.append(ellipse_band(cx, cy, mrx, mry, mw, 90, 270))
        out.append(ellipse_band(cx, cy, mrx, mry, mw, t, 90))
        out.append(ellipse_band(cx, cy, mrx, mry, mw, 270, 360 - t))
        out.append(hbar(-ri_side - ext, -(xo + g)))
        out.append(hbar(-(xi - g), ri_side + ext))
    elif v == 'axis':
        out.append(ellipse_ring(cx, cy, mrx, mry, mw))
        out.append(hbar(-R, -(xo + g)))
        out.append(hbar(xo + g, R))
    elif v == 'half':
        out.append(ellipse_band(cx, cy, mrx, mry, mw, 90, 270))
        out.append(hbar(-ri_side - ext, -(xo + g)))
        out.append(hbar(-(xi - g), ri_side + ext))
    else:
        raise SystemExit('unknown variant ' + v)
    return [round_d(d) for d in out]

# ------------------------------------------------------------------ type
def textpath(text, font, size, tracking, x=0.0, y=0.0):
    cmd = ['python3', '-I', TOOLS + '/textpath.py', '--text', text, '--font', font, '--size', str(size),
           '--tracking', str(tracking), '--kern', '--x', str(x), '--y', str(y)]
    j = json.loads(subprocess.check_output(cmd, text=True))
    j['d'] = round_d(j['d'])
    return j

def wordmark(size, tracking, x=0.0, y=0.0, word_extra=0.0):
    """'JAGA' and 'GLOBAL' as two separate paths, spaced like the single string (space + tracking) plus word_extra em."""
    full = textpath('JAGA GLOBAL', FONT_DISPLAY, size, tracking, x, y)
    gx = full['glyphs'][5]['x'] + word_extra * size
    jaga = textpath('JAGA', FONT_DISPLAY, size, tracking, x, y)
    glob = textpath('GLOBAL', FONT_DISPLAY, size, tracking, gx, y)
    return dict(jaga=jaga['d'], glob=glob['d'], width=full['width'] + word_extra * size, cap=full['capHeight'],
                glob_x=gx, jaga_w=jaga['width'])

# ------------------------------------------------------------------ svg assembly
def svg(vb, body, defs=''):
    x, y, w, h = vb
    head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{_f(x)} {_f(y)} {_f(w)} {_f(h)}">'
    return head + (f'<defs>{defs}</defs>' if defs else '') + body + '</svg>\n'

def path(d, fill):
    return f'<path fill="{fill}" d="{d}"/>'

def mark_svg(fill, h=64.0, p=M, defs=''):
    m = 0.04 * h
    body = ''.join(path(d, fill) for d in mark_paths(h / 2, h / 2, h, p))
    return svg((-m, -m, h + 2 * m, h + 2 * m), body, defs)

SILVER_GRADIENT = ('<linearGradient id="ag" x1="0" y1="0.41" x2="1" y2="0.59">'
                   '<stop offset="0" stop-color="#8d95a1"/><stop offset="0.38" stop-color="#f0f2f6"/>'
                   '<stop offset="0.62" stop-color="#c9ced6"/><stop offset="1" stop-color="#7a828e"/></linearGradient>')

LOCK = dict(
    mark_to_cap=1.42,    # mark height / cap height
    gap_caps=0.72,      # mark -> wordmark distance / cap height
    tracking=0.28,      # em
    word_extra=0.12,    # em added to the word space between JAGA and GLOBAL
)

def lockup_svg(col_mark, col_jaga, col_glob, p=M, L=LOCK):
    h = p['H']
    cap_target = h / L['mark_to_cap']
    size = cap_target / 0.72754                      # Inter Tight cap height = 0.72754 em
    wm = wordmark(size, L['tracking'], word_extra=L['word_extra'])
    cap = wm['cap']
    gap = L['gap_caps'] * cap
    # layout: mark at x in [0,h]; wordmark starts at h + gap; baseline so that cap centre = mark centre
    cy = h / 2
    base = cy + cap / 2
    wm = wordmark(size, L['tracking'], x=h + gap, y=base, word_extra=L['word_extra'])
    total_w = h + gap + wm['width']
    m = 0.04 * h
    body = ''.join(path(d, col_mark) for d in mark_paths(h / 2, cy, h, p))
    body += path(wm['jaga'], col_jaga) + path(wm['glob'], col_glob)
    return svg((-m, -m, total_w + 2 * m, h + 2 * m), body)

def stacked_svg(col_mark, col_jaga, col_glob, col_sub, p=M, L=LOCK):
    size = 100.0
    wm = wordmark(size, L['tracking'], word_extra=L['word_extra'])
    cap = wm['cap']
    hm = 2.6 * cap                                   # bigger mark when stacked
    gap = 0.7 * cap
    W = wm['width']
    cx = W / 2
    base = hm + gap + cap
    wm = wordmark(size, L['tracking'], x=0, y=base, word_extra=L['word_extra'])
    # sub line in JetBrains Mono, 0.16em tracking, cap ~ 0.42 of the wordmark cap
    sub_size = 0.42 * cap / 0.73
    sub = textpath('WEBDESIGN · NORDHORN', FONT_MONO, sub_size, 0.16)
    sub_base = base + 0.9 * cap + sub['capHeight']
    sub = textpath('WEBDESIGN · NORDHORN', FONT_MONO, sub_size, 0.16, x=cx - sub['width'] / 2, y=sub_base)
    total_h = sub_base
    m = 0.04 * total_h
    body = ''.join(path(d, col_mark) for d in mark_paths(cx, hm / 2, hm, p))
    body += path(wm['jaga'], col_jaga) + path(wm['glob'], col_glob) + path(sub['d'], col_sub)
    return svg((-m, -m, W + 2 * m, total_h + 2 * m), body)

def write(name, content, sub=''):
    d = os.path.join(HERE, sub) if sub else HERE
    os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, name)
    with open(fn, 'w', encoding='utf-8') as fh:
        fh.write(content)
    print('wrote', fn)

# ------------------------------------------------------------------ main
if __name__ == '__main__':
    if '--variants' in sys.argv:
        for v in ('closed', 'depth', 'depth-dash', 'eqfront', '3d', 'axis', 'half'):
            p = dict(M, variant=v)
            write(f'variant-{v}.svg', mark_svg(C['silver'], 64.0, p), 'work')
        sys.exit(0)
    write('mark.svg',        mark_svg(C['silver']))
    write('mark-light.svg',  mark_svg(C['black']))
    write('logo-dark.svg',   lockup_svg(C['silver'], C['white'], C['silver']))
    write('logo-light.svg',  lockup_svg(C['black'], C['black'], C['black']))
    write('stacked-dark.svg', stacked_svg(C['silver'], C['white'], C['silver'], C['muted']))
    # extra (not part of the required set): the mark with the website's silver gradient, for dark backgrounds
    write('mark-silver.svg', mark_svg('url(#ag)', defs=SILVER_GRADIENT))
