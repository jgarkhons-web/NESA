#!/usr/bin/env python3
"""JAGA Global - final logo system, round 3 ("J-Achse": one stroke system, wider J, curved latitude, pixel cuts).

    python3 build.py            -> writes all masters into this folder, then measures + checks
    python3 build.py --quick    -> masters + measurement only (no render tests)

Needs: skia-pathops + fonttools, python3 with fonttools for ../werkzeuge/textpath.py, Inter Tight TTFs in
../werkzeuge/fonts (or $JAGA_FONTS),
node + playwright for the render tests (check_render.js).

Construction unit: the mark is drawn on a 64-unit grid (H = 64 = outer diameter of the ring) and placed into ONE
master coordinate system (the 512 app-icon space, 1 unit = 5, mark from 96 to 416). Every logo file uses the
identical mark path string; files differ only in viewBox, colour and the surrounding type.
The mark is built from real primitives (jmark.py): circle/ellipse quarters, straight lines, one cubic per bowl
quarter - no sampled curves. Fill-only, no strokes, no transforms, no text. Boolean union via skia-pathops.
The pixel cuts (16/24/32/48 px) are separate drawings of the same construction on whole pixels.
Every type path is boolean-unioned (no overlapping contours: nonzero and evenodd render identically).
"""
import sys, os, re, json, math, subprocess, functools

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.environ.get('JAGA_TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'werkzeuge')
FONT_DIR = os.environ.get('JAGA_FONTS') or os.path.join(TOOLS, 'fonts')
sys.path.insert(0, HERE)
import pathops                                    # noqa: E402
import geom                                       # noqa: E402
import jmark                                      # noqa: E402
from geom import path_to_d, f3                    # noqa: E402

FONTS = {w: os.path.join(FONT_DIR, f'InterTight-{w}.ttf') for w in (600, 700, 800)}
FONT = FONTS[700]
FONT_MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'

# ------------------------------------------------------------------ colours (the only ones allowed)
BLACK, WHITE, SILVER, STEEL = '#060606', '#f2f4f7', '#c9ced6', '#6f7783'
# silver gradient for GLOBAL in logo-dark-silver.svg only: starts AT silver, one soft highlight that stays below
# JAGA's white (rel. luminance ~0.79 < 0.90), ends no darker than #b3b9c3 (no letter darker than ~0.48)
GRAD_STOPS = [(0, '#c9ced6'), (0.40, '#e4e7ec'), (0.70, '#c9ced6'), (1, '#b3b9c3')]

# ------------------------------------------------------------------ mark parameters (64-unit grid, y down)
HC = 0.875                     # horizontals = 0.875 x verticals (Inter Tight's O) - ONE stroke system for the whole mark
SV = 7.8                       # vertical stroke 7.8 = 39 master units (ring sides, J stem, J hook)
M = dict(
    cx=32, cy=32, R=32,
    ring=SV, pole=SV * HC,     # ring sides 39, poles 34.1 (inner ellipse rx 121, ry 125.9)
    line=SV, wb=SV * HC,       # J stem / hook 39, bowl bottom 34.1
    stem_r=40.9,               # right edge of the stem (stem 33.1 .. 40.9 = master 261.5 .. 300.5)
    stem_top=3.0,              # the stem starts inside the ring material (T-joint with the pole)
    bowl_w=24.6,               # outer width of the J bowl (hook outer edge at 16.3 = master 177.5)
    bowl_y=38.95,              # height where the bowl curves start (hook side); the stem side starts `lead` higher
    lead=1.0,                  # curvature onset 1 unit above the hook side -> soft stem->bowl transition
    bowl_bottom=50.3,          # outer bottom of the bowl (master 347.5)
    k_out=0.615, k_in=0.645,   # handle ratios (circle = 0.552): superelliptic bowl, measured on Inter Tight's J
    term_y=38.95,              # terminal: horizontal cut at this height
    eq_cx=32, eq_rx=25.0, eq_ry=6.5,   # equator = lower half of this ellipse (a latitude seen from above)
    eq_cross=31.2,             # height of the equator's centreline where it passes behind the stem
    eq_t=SV * HC,              # equator thickness 34.1 (vertical) = bowl bottom = ring poles
    eq_gap=7.0,                # knock-out: equator stops 7 units (35 master) before the stem, both sides
    right_stub=True,
)
M['eq_cy'] = M['eq_cross'] - M['eq_ry'] * math.sqrt(1 - ((M['stem_r'] - M['line'] / 2 - M['eq_cx']) / M['eq_rx']) ** 2)
GAP_MIN = 4.5                  # every gap >= 4.5 grid units = 22.5 master (~H/14); build aborts below
LINE_MIN = 64 / 16             # briefing rule 4: every line >= H/16
UNIT = 5.0                     # master units per grid unit (64 * 5 = 320 = 62.5 % of the 512 app icon)
ORIGIN = 96.0                  # grid (0,0) in master coordinates -> mark centred in the 512 icon

# ------------------------------------------------------------------ pixel cuts (px units, every straight edge on whole px)
# N tile size, R outer radius (mark = 2R), ring/pole widths, eq_t equator rows, eq_gap knock-out columns.
# J 'poly' = pixel_j (stem sx0..sx1, hook hx0..hx1, bottom rows by0..by1, terminal top), J 'curve' = jmark.j_path in px.
FAV = {
    # 16 px: J in 2-px strokes (as strong as the ring), equator one row, knock-out 2 px, NO right stub: a bar on both
    # sides of the stem would read as a struck-through J (currency sign) at this size
    16: dict(N=16, R=7, ring=2, pole=1.5, eq_t=1, eq_gap=2, right_stub=False, J='poly',
             j=dict(sx0=9, sx1=11, hx0=5, hx1=7, by0=11, by1=12, term=9, stem_top=2, ch=1, chs=1)),
    24: dict(N=24, R=11, ring=3, pole=2, eq_t=2, eq_gap=2, eq_dy=-0.5, right_stub=True, J='poly',
             j=dict(sx0=12, sx1=15, hx0=7, hx1=9, by0=16, by1=18, term=14, stem_top=3, ch=2, chs=1)),
    32: dict(N=32, R=14, ring=3, pole=3, eq_t=3, eq_gap=3, right_stub=True, J='curve',
             j=dict(line=3, wb=3, stem_r=20, stem_top=4, bowl_w=11, bowl_y=19, lead=0.5, bowl_bottom=24,
                    k_out=0.615, k_in=0.645, term_y=19, hook_w=3)),
    48: dict(N=48, R=21, ring=5, pole=4, eq_t=4, eq_gap=5, right_stub=True, J='curve',
             j=dict(line=5, wb=4, stem_r=30, stem_top=5, bowl_w=16, bowl_y=28, lead=0.5, bowl_bottom=36,
                    k_out=0.615, k_in=0.645, term_y=28, hook_w=5)),
}
FAV_RX = {16: 3, 24: 4.5, 32: 6, 48: 9}             # tile corner radius (= 3/16 of the tile)
FAV_MIN = {16: 0.9, 24: 1.5, 32: 1.75, 48: 2.6}    # smallest allowed gap per cut (px, measured incl. diagonals)


def snap3(pt):
    return (round(pt[0], 3), round(pt[1], 3))


def mark_geometry(p=M):
    """returns (pathops.Path in grid units, parts)"""
    return jmark.union(p, min_len=0.1)


def master_mark_d(p=M):
    g, q = mark_geometry(p)
    # place into master space and round there (so that straight edges come out as exact H/V commands)
    t = pathops.Path(); pen = t.getPen()
    from fontTools.pens.transformPen import TransformPen
    g.draw(TransformPen(pen, (UNIT, 0, 0, UNIT, ORIGIN, ORIGIN)))
    t = geom.clean(t, min_len=0.5, snap=snap3)       # no segment shorter than 0.5 master units
    return path_to_d(t), t, q


def j_proportions(p=M):
    """mark-J vs type-J: width / visible height (from the ring's inner edge at the stem to the bowl bottom)"""
    q = jmark.parts(p); ji = q['ji']
    xs = (ji['sl'] + ji['sr']) / 2
    top = p['cy'] - (p['R'] - p['pole']) * math.sqrt(1 - ((xs - p['cx']) / (p['R'] - p['ring'])) ** 2)
    w = (ji['sr'] - ji['hl']) * UNIT; h = (ji['bot'] - top) * UNIT
    return dict(w=w, h=h, ratio=w / h, stem=p['line'] * UNIT)


def eq_sagitta(p=M):
    """how far the visible left equator arm sags below its own chord (grid units) + chord angle"""
    q = jmark.parts(p); ji = q['ji']
    x0 = p['cx'] - (p['R'] - p['ring']); x1 = ji['sl'] - p['eq_gap']
    f = lambda x: jmark.eq_centre_y(p, x)
    y0, y1 = f(x0), f(x1)
    sag = max(f(x0 + (x1 - x0) * i / 400) - (y0 + (y1 - y0) * i / 400) for i in range(401))
    return sag, math.degrees(math.atan2(y1 - y0, x1 - x0))


def measure(p=M, verbose=True):
    """measured clearances of the master (grid units). Aborts the build if a gap is below GAP_MIN or a line below H/16."""
    r, q = jmark.clearances(p)
    ok = True
    rows = []
    for k, (v, a, b) in r.items():
        bad = v < GAP_MIN - 1e-6
        ok &= not bad
        where = '' if a is None else ' at master (%.1f,%.1f)' % (ORIGIN + UNIT * a[0], ORIGIN + UNIT * a[1])
        rows.append((k, v, bad, where))
    for k, v in jmark.widths(p).items():
        bad = v < LINE_MIN - 1e-6
        ok &= not bad
        rows.append((k + ' (width)', v, bad, ''))
    if verbose:
        print('measured clearances / widths (grid units, H = 64; gaps >= %.1f = %.1f master, lines >= H/16):' % (GAP_MIN, GAP_MIN * UNIT))
        for k, v, bad, where in rows:
            print('  %-46s %6.2f = H/%-5.1f %5.1f master %s%s' % (k, v, 64 / v, v * UNIT, 'TOO SMALL!' if bad else 'ok', where))
        jp = j_proportions(p); sag, ang = eq_sagitta(p)
        print('  mark-J: width %.1f, visible height %.1f -> ratio %.3f | stem %.1f = %.3f x type-J stem %.1f' % (
            jp['w'], jp['h'], jp['ratio'], jp['stem'], jp['stem'] / (STEMS[700] * L['size']), STEMS[700] * L['size']))
        print('  equator: crosses the stem at y %.2f, visible left arm sags %.2f grid below its chord (chord %.1f deg)' % (
            jmark.eq_centre_y(p, p['stem_r'] - p['line'] / 2), sag, ang))
    return ok, rows


def fav_cut(n):
    return jmark.pixel_cut(M, FAV[n])


def measure_fav(verbose=True):
    """pixel cuts: report every gap (incl. diagonals) in px"""
    ok = True
    for n, s in FAV.items():
        g, q = fav_cut(n)
        r = jmark.clearances_of(q, q['ji']['sl'], q['ji']['sr'], q['ji']['boti'], s['R'] / 32)
        mn = min(v[0] for v in r.values())
        good = mn >= FAV_MIN[n] - 1e-6
        ok &= good
        if verbose:
            print('  favicon-%d: ' % n + ', '.join('%s %.2f' % (k.split(' (')[0], v[0]) for k, v in r.items()) +
                  ' px -> min %.2f %s' % (mn, 'ok' if good else 'TOO SMALL'))
    return ok


# ------------------------------------------------------------------ type
@functools.lru_cache(maxsize=None)
def _textpath_raw(text, font, size, tracking, x, y):
    cmd = ['python3', '-I', TOOLS + '/textpath.py', '--text', text, '--font', font, '--size', repr(size),
           '--tracking', repr(tracking), '--kern', '--x', repr(x), '--y', repr(y)]
    return subprocess.check_output(cmd, text=True)


def union_d(d):
    """boolean union of every contour (removes overlaps: the crossbar of A lying on both legs, self-overlaps in G)"""
    return pathops.simplify(geom.to_path(d), fix_winding=True, keep_starting_points=False)


def textpath(text, font, size, tracking, x=0.0, y=0.0):
    j = json.loads(_textpath_raw(text, font, size, tracking, x, y))
    pth = union_d(j['d'])
    j['path'] = pth
    j['bounds'] = pth.bounds
    j['d'] = path_to_d(pth)                               # normalise + round to 3 decimals
    return j


def setword(text, font, size, tracking, x=0.0, y=0.0, kern_extra=None):
    """word with the font's kerning + tracking + extra pair kerning (em). Every glyph is set from textpath.py at its
    final position; the word is one boolean-unioned path. Returns d, bounds, per-glyph paths and positions."""
    kern_extra = kern_extra or {}
    run = json.loads(_textpath_raw(text, font, size, tracking, 0.0, 0.0))
    shift = 0.0; glyphs = []
    for i, g in enumerate(run['glyphs']):
        if i and (text[i - 1], text[i]) in kern_extra:
            shift += kern_extra[(text[i - 1], text[i])] * size
        if g['char'] == ' ':
            continue
        gj = textpath(g['char'], font, size, 0.0, x + g['x'] + shift, y)
        glyphs.append(dict(char=g['char'], path=gj['path'], bounds=gj['bounds']))
    acc = pathops.Path()
    for g in glyphs:
        acc = pathops.op(acc, g['path'], pathops.PathOp.UNION, fix_winding=True)
    acc = pathops.simplify(acc, fix_winding=True, keep_starting_points=False)
    return dict(d=path_to_d(acc), path=acc, bounds=acc.bounds, glyphs=glyphs, capHeight=run['capHeight'])


def optical_spacing(glyphs, cap_top, base, cap):
    """white space between neighbouring glyphs on cap height: per row the distance from the right ink edge of the left
    glyph to the left ink edge of the right glyph, each row capped at (row minimum + 0.25 cap), averaged.
    Returns [(pair, mean, min)]."""
    def edges(path):
        es = []
        for poly in geom.flatten(path, 0.5):
            for a, b in zip(poly, poly[1:] + poly[:1]):
                if a[1] != b[1]: es.append((a, b))
        return es
    def xs_at(es, y):
        out = []
        for (x0, y0), (x1, y1) in es:
            if (y0 - y) * (y1 - y) < 0:
                out.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
        return out
    res = []
    E = [edges(g['path']) for g in glyphs]
    n = int(base - cap_top)
    for i in range(len(glyphs) - 1):
        ds = []
        for k in range(n):
            y = cap_top + 0.5 + k
            a = xs_at(E[i], y); b = xs_at(E[i + 1], y)
            if a and b: ds.append(min(b) - max(a))
        mn = min(ds); cl = [min(d, mn + 0.25 * cap) for d in ds]
        res.append((glyphs[i]['char'] + glyphs[i + 1]['char'], sum(cl) / len(cl), mn))
    return res


L = dict(
    size=288.8,           # font size of the horizontal lockup - FIXED: cap 210.1, mark/cap 1.52, J-stem of the type 43.9
    tracking=0.28,        # em, "JAGA GLOBAL" (website nav: .30em; .28 balances the mark)
    word_extra=0.04,      # em added to the word space (keeps JAGA | GLOBAL apart in the one-colour version)
    gap_caps=0.80,        # ink gap mark -> J, in cap heights (>= 1.6 x letter gap)
)
# extra pair kerning for GLOBAL (em, written as units at the lockup size 288.8): the L's arm only sits on the baseline
# and the O curves away -> L|O was a hole (+28 % white). -28 closes it. G|L and O|B were then the tightest pairs and
# open by 6 and 10 units, so that GLOBAL's rhythm (mean ~133) comes close to JAGA's (~140).
KERN_GLOBAL = {('G', 'L'): 6 / 288.8, ('L', 'O'): -28 / 288.8, ('O', 'B'): 10 / 288.8}
CAP = 0.72754             # Inter Tight cap height / em (1490/2048, all weights)
STEMS = {600: 267 / 2048, 700: 311 / 2048, 800: 355 / 2048}   # vertical stem of the J per em
GLYPH_CONTOURS = {'J': 1, 'A': 2, 'G': 1, 'L': 1, 'O': 2, 'B': 3}


def wordmark(size, x, base, t=None, extra=None):
    t = L['tracking'] if t is None else t
    extra = L['word_extra'] if extra is None else extra
    full = json.loads(_textpath_raw('JAGA GLOBAL', FONT, size, t, 0.0, 0.0))
    gx_rel = full['glyphs'][5]['x'] + extra * size
    lsb = textpath('J', FONT, size, 0)['bounds'][0]       # ink offset of the J
    jaga = setword('JAGA', FONT, size, t, x - lsb, base)
    glob = setword('GLOBAL', FONT, size, t, x - lsb + gx_rel, base, KERN_GLOBAL)
    xmin = jaga['bounds'][0]; xmax = glob['bounds'][2]
    return dict(jaga=jaga['d'], glob=glob['d'], xmin=xmin, xmax=xmax, cap=size * CAP,
                ymin=min(jaga['bounds'][1], glob['bounds'][1]), ymax=max(jaga['bounds'][3], glob['bounds'][3]),
                jaga_b=jaga['bounds'], glob_b=glob['bounds'], jaga_g=jaga['glyphs'], glob_g=glob['glyphs'])


def svg(vb, body, defs='', size=None):
    """size = (width, height) in px for the root element (natural size in <img>, mail, CMS, Office); viewBox unchanged"""
    x, y, w, h = vb
    wh = f' width="{f3(size[0])}" height="{f3(size[1])}"' if size else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg"{wh} viewBox="{f3(x)} {f3(y)} {f3(w)} {f3(h)}">'
            + (f'<defs>{defs}</defs>' if defs else '') + body + '</svg>\n')


def by_h(vb, h):
    return (round(h * vb[2] / vb[3], 1), h)


def by_w(vb, w):
    return (w, round(w * vb[3] / vb[2], 1))


def P(d, fill, extra=''):
    return f'<path{extra} fill="{fill}" d="{d}"/>'


MK0, MK1 = ORIGIN, ORIGIN + 64 * UNIT               # mark extent in master coords
MC = (MK0 + MK1) / 2                                # mark centre (256)


def css_grad(gid, bx0, by0, bx1, by1, deg=100, stops=GRAD_STOPS):
    """CSS-like linear-gradient(deg) over a box, as a userSpaceOnUse SVG gradient"""
    th = math.radians(deg); dx, dy = math.sin(th), -math.cos(th)
    w, h = bx1 - bx0, by1 - by0; half = (abs(w * dx) + abs(h * dy)) / 2
    cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
    st = ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{f3(cx - dx * half)}" y1="{f3(cy - dy * half)}" '
            f'x2="{f3(cx + dx * half)}" y2="{f3(cy + dy * half)}">{st}</linearGradient>')


AVATAR = 0.79       # round avatars: mark = 79 % of the circle -> J and equator carry the disc (no ring-in-a-circle button)


def build_all(p=M):
    mark_d, mark_path, q = master_mark_d(p)
    H = MK1 - MK0
    out = {}
    # ---- mark
    m = 0.04 * H
    vb_mark = (MK0 - m, MK0 - m, H + 2 * m, H + 2 * m)
    out['mark.svg'] = svg(vb_mark, P(mark_d, SILVER), size=(64, 64))
    out['mark-light.svg'] = svg(vb_mark, P(mark_d, BLACK), size=(64, 64))
    # ---- app icons (512): with built-in corner radius (tiles) and full-bleed square (iOS/Android round the corners
    #      themselves - otherwise they would be rounded twice)
    out['app-icon.svg'] = svg((0, 0, 512, 512), '<rect id="bg" width="512" height="512" rx="112" fill="#060606"/>' + P(mark_d, SILVER), size=(512, 512))
    out['app-icon-square.svg'] = svg((0, 0, 512, 512), '<rect id="bg" width="512" height="512" fill="#060606"/>' + P(mark_d, SILVER), size=(512, 512))
    # ---- round avatars (Google, WhatsApp, Instagram ...): full-bleed square, the platform cuts the circle;
    #      mark at 79 % of the diameter. Same mark path, only the viewBox is tighter.
    side = H / AVATAR; a0 = MC - side / 2
    out['avatar-round.svg'] = svg((a0, a0, side, side), f'<rect id="bg" x="{f3(a0)}" y="{f3(a0)}" width="{f3(side)}" height="{f3(side)}" fill="#060606"/>'
                                  + P(mark_d, SILVER), size=(512, 512))
    # ---- pixel cuts: favicon tiles (dark tile, mark = 87.5 %) and the same drawings without the tile
    fav_d = {}
    for n in FAV:
        g, _ = fav_cut(n)
        d = path_to_d(geom.clean(g, 0.02, snap3)); fav_d[n] = d
        out[f'favicon-{n}.svg'] = svg((0, 0, n, n), f'<rect id="bg" width="{n}" height="{n}" rx="{f3(FAV_RX[n])}" fill="#060606"/>'
                                      + P(d, SILVER), size=(n, n))
        if n in (16, 24, 32):
            out[f'mark-{n}.svg'] = svg((0, 0, n, n), P(d, SILVER), size=(n, n))
            out[f'mark-{n}-light.svg'] = svg((0, 0, n, n), P(d, BLACK), size=(n, n))
    out['favicon.svg'] = out['favicon-32.svg']          # vector favicon = the 32 px drawing (see README)
    # ---- horizontal lockup
    size = L['size']
    cap = size * CAP
    cx_, cy_, _ = geom.centroid(mark_geometry(p)[0])
    opt_dy = cy_ - 32.0
    base = MC + opt_dy * UNIT + cap / 2                  # cap-height centre on the mark's area centroid
    gap = L['gap_caps'] * cap
    wm = wordmark(size, MK1 + gap, base)
    x0 = MK0 - m; x1 = wm['xmax'] + m
    vb_logo = (x0, MK0 - m, x1 - x0, H + 2 * m)
    out['logo-dark.svg'] = svg(vb_logo, P(mark_d, SILVER) + P(wm['jaga'], WHITE) + P(wm['glob'], SILVER), size=by_h(vb_logo, 40))
    out['logo-light.svg'] = svg(vb_logo, P(mark_d, BLACK) + P(wm['jaga'], BLACK) + P(wm['glob'], BLACK), size=by_h(vb_logo, 40))
    # ---- silver (screen only): ONE gradient, on GLOBAL only; the mark stays flat silver (no coin/medal effect)
    gb = wm['glob_b']
    out['logo-dark-silver.svg'] = svg(vb_logo, P(mark_d, SILVER) + P(wm['jaga'], WHITE) + P(wm['glob'], 'url(#sg)'),
                                      css_grad('sg', gb[0], gb[1], gb[2], gb[3]), size=by_h(vb_logo, 40))
    # ---- wordmark alone (same coordinates as in the lockup)
    ink_h = wm['ymax'] - wm['ymin']
    mw = 0.04 * ink_h
    vb_wm = (wm['xmin'] - mw, wm['ymin'] - mw, wm['xmax'] - wm['xmin'] + 2 * mw, ink_h + 2 * mw)
    out['wordmark-dark.svg'] = svg(vb_wm, P(wm['jaga'], WHITE) + P(wm['glob'], SILVER), size=by_w(vb_wm, 300))
    out['wordmark-light.svg'] = svg(vb_wm, P(wm['jaga'], BLACK) + P(wm['glob'], BLACK), size=by_w(vb_wm, 300))
    # ---- stacked
    st = stacked(mark_d, p)
    out['stacked-dark.svg'] = st['make']('dark')
    out['stacked-light.svg'] = st['make']('light')
    meta = dict(opt_dy=opt_dy, size=size, cap=cap, gap=gap, base=base, vb_logo=vb_logo, wm=wm, mark_d=mark_d,
                mark_path=mark_path, stacked=st, fav_d=fav_d)
    return out, meta


ST = dict(mark_caps=2.0,        # mark = 2.0 x cap height of JAGA
          w_jaga=700, w_glob=800,   # 700 is the lead weight everywhere; only the small GLOBAL line is one step heavier
          gap_caps=0.62, line_gap_caps=0.42, sub=True, sub_tracking=0.16, sub_gap_caps=0.62,
          overhang_caps=0.13)   # the J's hook hangs out to the left (optical alignment of the left edge)


def stacked(mark_d, p):
    H = MK1 - MK0
    cap1 = H / ST['mark_caps']
    s1 = cap1 / CAP
    t = L['tracking']
    fj, fg = FONTS[ST['w_jaga']], FONTS[ST['w_glob']]
    ov = ST['overhang_caps'] * cap1
    j1 = setword('JAGA', fj, s1, t)
    wj = j1['bounds'][2] - j1['bounds'][0]
    target = wj - ov                                       # GLOBAL = JAGA minus the J-hook overhang
    s2 = s1 * 0.62
    for _ in range(6):                                     # tracking + kerning are in em -> iterate width match
        g2 = setword('GLOBAL', fg, round(s2, 4), t, 0, 0, KERN_GLOBAL)
        s2 *= target / (g2['bounds'][2] - g2['bounds'][0])
    s2 = round(s2, 4)
    cap2 = s2 * CAP
    y1 = MK1 + ST['gap_caps'] * cap1 + cap1                # baseline JAGA
    y2 = y1 + ST['line_gap_caps'] * cap1 + cap2            # baseline GLOBAL
    gg = setword('GLOBAL', fg, s2, t, 0, y2, KERN_GLOBAL); x_g = MC - (gg['bounds'][0] + gg['bounds'][2]) / 2
    gg = setword('GLOBAL', fg, s2, t, x_g, y2, KERN_GLOBAL)
    # JAGA: right edge flush with GLOBAL (A foot / L arm), left edge = J hook overhangs by `ov`
    jj = setword('JAGA', fj, s1, t, 0, y1); x_j = gg['bounds'][2] - jj['bounds'][2]
    jj = setword('JAGA', fj, s1, t, x_j, y1)
    bottom = y2; sub_d = None; sub_info = {}
    if ST['sub']:
        # sub line in JetBrains Mono, justified to the optical block width (= GLOBAL ink width), centred on the mark
        txt = 'WEBDESIGN · NORDHORN'
        w_blk = gg['bounds'][2] - gg['bounds'][0]
        ssz = 20.0
        for _ in range(5):
            sb = textpath(txt, FONT_MONO, round(ssz, 4), ST['sub_tracking'])['bounds']
            ssz *= w_blk / (sb[2] - sb[0])
        ssz = round(ssz, 4)
        sub = textpath(txt, FONT_MONO, ssz, ST['sub_tracking'])
        ys = y2 + ST['sub_gap_caps'] * cap1 + sub['capHeight']
        sub = textpath(txt, FONT_MONO, ssz, ST['sub_tracking'], 0, ys)
        xs = MC - (sub['bounds'][0] + sub['bounds'][2]) / 2
        sub = textpath(txt, FONT_MONO, ssz, ST['sub_tracking'], xs, ys)
        sub_d = sub['d']; bottom = ys
        sub_info = dict(size=ssz, cap=sub['capHeight'])
    xmin = min(jj['bounds'][0], gg['bounds'][0], MK0); xmax = max(jj['bounds'][2], gg['bounds'][2], MK1)
    if sub_d:
        sb = geom.to_path(sub_d).bounds; xmin = min(xmin, sb[0]); xmax = max(xmax, sb[2])
    Ht = bottom - MK0
    m = 0.04 * Ht
    # viewBox symmetric about the mark axis: the J hook's overhang is optical, so the file's centre must be the
    # mark's centre (whoever centres the SVG in a layout centres the logo correctly)
    half = max(MC - xmin, xmax - MC) + m
    vb = (MC - half, MK0 - m, 2 * half, Ht + 2 * m)

    def make(mode):
        if mode == 'dark':     # sub line in silver (12.8:1 on #060606) - it carries "webdesign" on signs and vehicles
            b = P(mark_d, SILVER) + P(jj['d'], WHITE) + P(gg['d'], SILVER) + (P(sub_d, SILVER) if sub_d else '')
        else:                  # everything #060606: survives stamp, fax, one-colour print
            b = P(mark_d, BLACK) + P(jj['d'], BLACK) + P(gg['d'], BLACK) + (P(sub_d, BLACK) if sub_d else '')
        return svg(vb, b, size=by_h(vb, 200))
    return dict(make=make, s1=s1, s2=s2, cap1=cap1, cap2=cap2, ov=ov, vb=vb, sub=sub_info,
                stem_jaga=STEMS[ST['w_jaga']] * s1, stem_glob=STEMS[ST['w_glob']] * s2,
                jaga_b=jj['bounds'], glob_b=gg['bounds'], jaga_g=jj['glyphs'], glob_g=gg['glyphs'], y1=y1, y2=y2)


def write_all(out):
    for name, content in out.items():
        with open(os.path.join(HERE, name), 'w', encoding='utf-8') as fh:
            fh.write(content)
    print('wrote', ', '.join(sorted(out)))


def report(meta, p=M):
    cx, cy, area = geom.centroid(mark_geometry(p)[0])
    n = geom.count_segments(meta['mark_path'])
    print('  mark path: %d lines + %d cubics in %d contours, %d bytes' % (n['lineTo'], n['curveTo'],
          len(list(meta['mark_path'].contours)), len(meta['mark_d'])))
    jn = geom.count_segments(jmark.j_path(p)[0])
    print('  J outline: %d lines + %d cubics' % (jn['lineTo'], jn['curveTo']))
    print('  mark centroid %.2f / %.2f (centre 32/32) -> lockup baseline shifted %.2f grid units' % (cx, cy, meta['opt_dy']))
    s = meta['size']
    print('  lockup: font %.1f, cap %.1f, mark/cap %.3f, gap/cap %.2f | ring side %.1f, J stem %.1f, type-J stem %.1f'
          ' -> mark/type %.2f | horizontals %.1f (bowl, equator, poles)' % (
              s, meta['cap'], 320 / meta['cap'], meta['gap'] / meta['cap'], p['ring'] * UNIT, p['line'] * UNIT,
              STEMS[700] * s, p['line'] * UNIT / (STEMS[700] * s), p['eq_t'] * UNIT))
    st = meta['stacked']
    print('  stacked: JAGA %d @ %.1f (cap %.1f, stem %.1f) | GLOBAL %d @ %.1f (cap %.1f, stem %.1f) -> stem ratio %.2f'
          ' | overhang %.1f | ring/JAGA-stem %.2f, mark-J/JAGA-stem %.2f | sub %.1f (cap %.1f) | viewBox %s' % (
              ST['w_jaga'], st['s1'], st['cap1'], st['stem_jaga'], ST['w_glob'], st['s2'], st['cap2'], st['stem_glob'],
              st['stem_glob'] / st['stem_jaga'], st['ov'], p['ring'] * UNIT / st['stem_jaga'],
              p['line'] * UNIT / st['stem_jaga'], st['sub'].get('size', 0), st['sub'].get('cap', 0),
              ' '.join(f3(v) for v in st['vb'])))
    # optical letter spacing (horizontal lockup and stacked)
    wm = meta['wm']; base = meta['base']; cap = meta['cap']
    ok = True
    for name, gl, b, c in (('JAGA', wm['jaga_g'], base, cap), ('GLOBAL', wm['glob_g'], base, cap),
                           ('stacked GLOBAL', st['glob_g'], st['y2'], st['cap2'])):
        sp = optical_spacing(gl, b - c, b, c)
        mean = sum(v for _, v, _ in sp) / len(sp)
        dev = max(abs(v / mean - 1) for _, v, _ in sp)
        print('  spacing %-15s ' % name + '  '.join('%s %.1f (min %.1f)' % (k, v, mn) for k, v, mn in sp) +
              '  | mean %.1f, max deviation %.1f %%' % (mean, 100 * dev))
        if 'GLOBAL' in name and dev > 0.06:
            ok = False; print('    -> GLOBAL pairs not within +-6 % of their mean')
    return ok


LOGO_FILES = ['logo-dark', 'logo-light', 'logo-dark-silver', 'stacked-dark', 'stacked-light', 'mark', 'mark-light',
              'wordmark-dark', 'wordmark-light', 'app-icon', 'app-icon-square', 'avatar-round']
FAV_FILES = ['favicon', 'favicon-16', 'favicon-24', 'favicon-32', 'favicon-48',
             'mark-16', 'mark-16-light', 'mark-24', 'mark-24-light', 'mark-32', 'mark-32-light']
ALL_FILES = LOGO_FILES + FAV_FILES


def contour_check(meta):
    """after the union every glyph must have exactly its natural contours (A = outline + counter, B = 3 ...)"""
    ok = True; msg = []
    for name, gl in (('JAGA', meta['wm']['jaga_g']), ('GLOBAL', meta['wm']['glob_g']),
                     ('st-JAGA', meta['stacked']['jaga_g']), ('st-GLOBAL', meta['stacked']['glob_g'])):
        for g in gl:
            n = len(list(g['path'].contours))
            if n != GLYPH_CONTOURS[g['char']]:
                ok = False; msg.append('%s %s has %d contours' % (name, g['char'], n))
    # and the written word paths: number of contours = sum over the glyphs (nothing merged, nothing left over)
    for k, gl in (('jaga', meta['wm']['jaga_g']), ('glob', meta['wm']['glob_g'])):
        n = len(list(geom.to_path(meta['wm'][k]).contours)); want = sum(GLYPH_CONTOURS[g['char']] for g in gl)
        if n != want: ok = False; msg.append('%s path has %d contours, expected %d' % (k, n, want))
    print('  glyph contours (A = 2, B = 3, O = 2, J/G/L = 1):', 'ok' if ok else 'BAD ' + '; '.join(msg))
    return ok


def pixel_edge_check(n, alpha):
    """alpha = coverage 0..255 per pixel. Pixel cut rendered at n px, scale 1: in the region of the equator arms and the stem (every pixel within 1 px of an
    arm or of the stem, but not touching the ring or the J's bowl) every pixel must be fully on or fully off."""
    g, q = fav_cut(n)
    ring = q['ring']; sl, sr = q['ji']['sl'], q['ji']['sr']
    ys = [r[1] for r in q['rects']] + [r[3] for r in q['rects']]
    y0, y1 = int(min(ys)) - 1, int(max(ys)) + 1
    bad = 0
    for y in range(max(0, y0), min(n, y1)):
        for x in range(n):
            if not (any(r[0] - 1 <= x < r[2] + 1 for r in q['rects']) or sl - 1 <= x < sr + 1):
                continue
            px = geom.rect_path(x, y, x + 1, y + 1)
            if pathops.op(px, ring, pathops.PathOp.INTERSECTION).area > 1e-6:
                continue                              # the ring is round: anti-aliasing there is expected
            a = alpha[y * n + x]
            if 6 < a < 249: bad += 1
    return bad


def checks(files=None, render=True):
    """same mark path in every logo file, svgcheck clean, fill-only, colour whitelist, width/height, no tiny segments,
    + render tests: nonzero == evenodd (pixel-identical), pixel cuts without half-covered pixels on the straight edges"""
    ok = True
    allowed = {BLACK, WHITE, SILVER, STEEL}
    files = files or [os.path.join(HERE, n + '.svg') for n in ALL_FILES]
    ref = re.findall(r'<path[^>]*d="([^"]+)"', open(os.path.join(HERE, 'mark.svg')).read())[0]
    res = subprocess.run(['python3', '-I', TOOLS + '/svgcheck.py'] + files, capture_output=True, text=True)
    for line in res.stdout.splitlines():
        r = json.loads(line); n = os.path.basename(r['file'])
        s = open(r['file']).read()
        fills = set(r['fills'])
        grad = set(re.findall(r'stop-color="([^"]+)"', s))
        ok_fills = allowed | ({'#000000', '#ffffff'} if '/mono/' in r['file'] else set())   # package: svg/mono/*
        bad = [f for f in fills if f not in ok_fills and not f.startswith('url(')]
        if n != 'logo-dark-silver.svg' and (grad or any(f.startswith('url(') for f in fills)): bad.append('gradient')
        pixel = n.startswith('favicon') or re.match(r'mark-\d+', n)
        has_mark = not n.startswith('wordmark') and not pixel
        same = (ref in s) if has_mark else True
        dec = re.findall(r'\d\.\d{4,}', s)
        if dec: bad.append('>3 decimals')
        if r['warnings']: bad += [w for w in r['warnings'] if 'gradient' not in w or n != 'logo-dark-silver.svg']
        flag = not r['errors'] and r['stroke_attrs'] == 0 and r['transforms'] == 0 and not bad and same
        ok &= flag
        print('  %-24s %s errors=%d strokes=%d transforms=%d size=%s fills=%s %s%s' % (
            n, 'OK ' if flag else 'BAD', len(r['errors']), r['stroke_attrs'], r['transforms'],
            'x'.join(r.get('size', ['-'])), sorted(fills),
            'mark=identical' if has_mark and same else ('pixel cut' if pixel else ''), (' bad=' + str(bad)) if bad else ''))
    # segment hygiene of the master path
    t = geom.to_path(ref)
    short = [(v, pts) for segs in geom.segments(t) for v, pts in segs
             if (math.dist(pts[0], pts[-1]) if v == 'lineTo' else sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))) < 0.5]
    print('  master path segments < 0.5 units: %d' % len(short))
    ok &= not short
    if render:
        rr = subprocess.run(['node', os.path.join(HERE, 'check_render.js')] + files, capture_output=True, text=True)
        if rr.returncode == 2: print(rr.stderr[-2000:]); return False
        for line in rr.stdout.splitlines():
            r = json.loads(line); n = os.path.basename(r['file'])
            msg = '  %-24s nonzero vs evenodd @%dx%d: %d px differ' % (n, r['w'], r['h'], r['diff'])
            good = r['diff'] == 0
            if r.get('n'):
                # transparent cuts: coverage = alpha; tiles (dark tile + silver mark): coverage from the red channel
                cov = r['alpha'] if min(r['alpha']) < 255 else [round((v - 6) * 255 / (201 - 6)) for v in r['red']]
                part = pixel_edge_check(r['n'], cov)
                msg += ' | %d px: %d half-covered px on the straight edges (arms, stem)' % (r['n'], part)
                good &= part == 0
            ok &= good
            print(msg + ('' if good else '  <- BAD'))
    print('checks:', 'all OK' if ok else 'FAILED')
    return ok


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--check':          # check other files (e.g. the package): build.py --check a.svg ...
        sys.exit(0 if checks(sys.argv[2:]) else 1)
    gap_ok, _ = measure()
    fav_ok = measure_fav()
    if not (gap_ok and fav_ok):
        sys.exit('ABORT: a clearance is below the minimum - nothing written')
    out, meta = build_all()
    write_all(out)
    sp_ok = report(meta)
    c_ok = contour_check(meta)
    if '--quick' not in sys.argv:
        sys.exit(0 if (checks() and sp_ok and c_ok) else 1)
