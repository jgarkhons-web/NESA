#!/usr/bin/env python3
"""JAGA Global - MERIDIAN, final logo system (developed from the draft concepts/meridian: strong ring, slim meridian
ellipse, equator as two strokes knocked out behind the meridian).

    ../../venv/bin/python build.py            -> writes all 23 files into this folder, measures, checks, renders sheet.png
    ../../venv/bin/python build.py --quick    -> files + measurement only (no render tests, no sheet)
    ../../venv/bin/python build.py --check a.svg ...   -> checks other files (e.g. the package)

Needs: skia-pathops + fonttools (venv), system python3 with fonttools for tools/textpath.py,
node + playwright for the render tests (check_render.js) and the sheet.

Construction (mmark.py): grid H = 64 = outer diameter of the ring, centre (32, 32), y down. The mark = disc minus three
counters (left crescent, right crescent, meridian lens), every edge an exact elliptical / circular arc (cubic, <= 90
degrees per piece) or a straight line. ONE stroke system:
    ring side      V           = 7.5    (= 37.5 master units)
    meridian       V / sqrt 2  = 5.303  (the meridian is the ring seen at 45 degrees: half the visible depth)
    every horizontal / every gap = meridian x 0.875 = 4.640  (ring pole 6.5625 = V x 0.875, equator, meridian at the
                                   pole, knock-out gap) - 0.875 = Inter Tight's horizontal / vertical stroke ratio
The mark sits in ONE master coordinate system (the 512 app-icon space, 1 grid unit = 5, mark 96..416); every master
file uses the character-identical mark path. Fill-only, no strokes, no transforms, no text, no overlapping contours.
The pixel cuts 16/24/32/48 (pixelart.py) are separate hand-hinted drawings on whole pixels, used 1:1 only.
The wordmark code (type block below) is copied verbatim from ../final/build.py: both systems share one wordmark.
"""
import sys, os, re, json, math, subprocess, functools

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.environ.get('JAGA_ARBEITSORDNER', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'source'))
TOOLS = SP + '/tools'
SISTER = SP + '/concepts/final'                    # read only: wordmark identity check
sys.path.insert(0, HERE)
import pathops                                    # noqa: E402
import geom                                       # noqa: E402
import mmark                                      # noqa: E402
import pixelart                                   # noqa: E402
from geom import path_to_d, f3                    # noqa: E402

FONTS = {w: SP + f'/fonts/ttf/InterTight-{w}.ttf' for w in (600, 700, 800)}
FONT = FONTS[700]
FONT_MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'
FONT_MONO_SB = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-SemiBold.ttf'

# ------------------------------------------------------------------ colours (the only ones allowed)
BLACK, WHITE, SILVER, STEEL = '#060606', '#f2f4f7', '#c9ced6', '#6f7783'
# silver gradient for GLOBAL in logo-dark-silver.svg only (CSS 100deg over GLOBAL's ink box): starts and ENDS at the
# flat silver of the mark (never darker), one soft highlight that stays below JAGA's #f2f4f7 in every channel.
GRAD_STOPS = [(0, '#c9ced6'), (0.45, '#e6e9ee'), (1, '#c9ced6')]
# light scheme: mark + JAGA #060606, GLOBAL (and the stacked sub line) #6f7783 (4.5 : 1 on white) - the same
# hierarchy as on dark (JAGA brightest, GLOBAL one step quieter). One-colour jobs use the package's mono files.

# ------------------------------------------------------------------ mark parameters (64-unit grid, y down)
HC = 0.875                     # horizontal : vertical (Inter Tight's O)
V = 7.5                        # ring side (was 8: at the heavy limit of the favicon)
MW = V / math.sqrt(2)          # meridian 5.303
M = dict(
    R=32,
    ring=V, pole=V * HC,       # 7.5 / 6.5625 -> ring counter = ellipse 24.5 x 25.4375 (the ring breathes like an O)
    mer_rx=10.75,              # meridian centre line half-width at the equator (outer 13.40, lens 16.20 wide)
    mer_w=MW,                  # meridian stroke at the equator
    neck=MW * HC,              # lens tip -> ring counter: the meridian at the pole is as strong as the equator
    land=0.75,                 # outer meridian ellipse ends 0.75 inside the ring material (no wedge at the junction)
    eq_w=MW * HC,              # equator stroke 4.64
    gap=MW * HC,               # knock-out stub end -> meridian 4.64 (gap = stroke: reads as "behind", not as "cut")
    fillet=2.0,                # crescent tips rounded with r 2 (tip width 4 = H/16): no sharp wedge at the poles
    k_lens=0.6,                # lens = superellipse (handle 0.6 instead of 0.552): blunt tips, radius 3.27 >= H/24
)
LINE_MIN = 64 / 16             # every line and every counter tip >= H/16 = 4
GAP_MIN = 4.5                  # every gap >= 4.5 (~H/14)
UNIT = 5.0                     # master units per grid unit (64 * 5 = 320 = 62.5 % of the 512 app icon)
ORIGIN = 96.0                  # grid (0,0) in master coordinates -> mark centred in the 512 icon


def snap3(pt):
    return (round(pt[0], 3), round(pt[1], 3))


def mark_geometry(p=M):
    """(pathops.Path in grid units, info)"""
    cont, info = mmark.mark_contours(p)
    return mmark.to_pathops(cont), info


def master_mark_d(p=M):
    cont, info = mmark.mark_contours(p)
    t = mmark.to_pathops(cont, UNIT, ORIGIN, ORIGIN)
    t = geom.clean(t, min_len=0.5, snap=snap3)          # no segment shorter than 0.5 master units, 3 decimals
    return path_to_d(t), t, info


def measure(p=M, verbose=True):
    """measured widths / clearances of the master (grid units). Aborts the build if a line or counter tip is below
    H/16 or a gap below GAP_MIN, or if the stroke system is broken."""
    r, cont, info = mmark.measure(p)
    lines = ['ring side', 'ring pole', 'equator', 'meridian at equator', 'meridian min (visible part)',
             'meridian at the pole (lens tip -> ring)']
    gaps = ['knock-out gap stub -> meridian', 'crescent width at the equator', 'lens width',
            'counter above stub (stub top -> fillet)']
    ok = True
    rows = []
    for k, v in r.items():
        lim = LINE_MIN if k in lines else (GAP_MIN if k in gaps else None)
        bad = lim is not None and v < lim - 1e-6
        ok &= not bad
        rows.append((k, v, lim, bad))
    tip = 2 * p['fillet']
    ok &= tip >= LINE_MIN - 1e-9 and r['lens tip radius'] >= 64 / 24
    # stroke system: meridian = ring / sqrt 2, horizontals = meridian x HC, pole = ring x HC
    sysok = (abs(p['mer_w'] - p['ring'] / math.sqrt(2)) < 1e-9 and abs(p['pole'] - p['ring'] * HC) < 1e-9
             and all(abs(p[k] - p['mer_w'] * HC) < 1e-9 for k in ('eq_w', 'gap', 'neck')))
    ok &= sysok
    if verbose:
        print('master (grid units, H = 64; lines and counter tips >= H/16 = 4, gaps >= %.1f):' % GAP_MIN)
        for k, v, lim, bad in rows:
            print('  %-44s %6.2f = H/%-5.1f %6.1f master  %s' % (k, v, 64 / v if v else 0, v * UNIT,
                  'TOO SMALL!' if bad else ('ok' if lim else '')))
        print('  crescent tip width (2 x fillet) %.2f = H/%.0f | lens tip radius %.2f (>= H/24 = 2.67)' % (
            tip, 64 / tip, r['lens tip radius']))
        print('  stroke system: ring %.3f | meridian %.3f = ring/sqrt2 | pole %.4f = ring x %.3f | equator = gap = neck '
              '%.3f = meridian x %.3f -> %s' % (p['ring'], p['mer_w'], p['pole'], HC, p['eq_w'], HC, 'ok' if sysok else 'BROKEN'))
        print('  smallest line / gap %.3f -> master drawing needs D >= %.1f device px for 2 px (one full pixel row at any'
              ' phase) -> MASTER_MIN_D = %d' % (p['eq_w'], 2 * 64 / p['eq_w'], MASTER_MIN_D))
    return ok, r



# ------------------------------------------------------------------ pixel cuts (pixelart.py: binary masks, # = on)
FAV_RX = {16: 3, 24: 4.5, 32: 6, 48: 9}             # tile corner radius (= 3/16 of the tile)
# rows where the top/bottom mirror symmetry is broken ON PURPOSE: at 16 and 48 the equator has an odd number of rows
# and sits half a pixel below the centre (a latitude seen slightly from above); 24 and 32 are fully symmetric.
EQ_ASYM = {16: {7, 8}, 24: set(), 32: set(), 48: {22, 25}}


def px_mask(n):
    return mmark.mask_from_ascii(pixelart.rows(n))


def px_path(n):
    return mmark.mask_to_path(px_mask(n))


def _runs(seq):
    out = []
    for v in seq:
        if out and out[-1][0] == v: out[-1][1] += 1
        else: out.append([v, 1])
    return out


def _inner(seq):
    """runs between the first and the last 'on' pixel"""
    r = _runs(seq)
    if r and r[0][0] == 0: r = r[1:]
    if r and r[-1][0] == 0: r = r[:-1]
    return [n for _, n in r]


def px_metrics(m):
    N = len(m); c = N // 2; w = max(2, N // 5)
    mid = list(range(c - w, c + w))
    first = {y: _inner(m[y])[0] for y in mid}
    med = sorted(first.values())[len(mid) // 2]
    eq = [y for y in mid if first[y] > med + 1]
    above = min(eq) - 1
    a = _inner(m[above]); e = _inner(m[eq[len(eq) // 2]])
    col = _inner([m[y][c] for y in range(N)])
    return dict(N=N, ring=a[0], crescent=a[1], meridian=a[2], lens=a[3], eq_rows=eq, stub=e[0] - a[0], gap=e[1],
                pole_neck=col[0], mark_w=sum(_inner(m[c - 1])), runs_eq=e, runs_above=a)


def measure_px(verbose=True):
    ok = True
    for n in sorted(pixelart.ART):
        m = px_mask(n)
        N = len(m)
        assert all(len(r) == N for r in m), 'raster %d is not square' % n
        dfx = mmark.mask_defects(m)
        lr = all(m[y][x] == m[y][N - 1 - x] for y in range(N) for x in range(N))
        tb_rows = {y for y in range(N) if m[y] != m[N - 1 - y]}
        tb = tb_rows == EQ_ASYM[n]
        q = px_metrics(m)
        # the path written into the files covers exactly the mask (every edge on whole pixels)
        cov = mmark.coverage(px_path(n), N)
        exact = all((cov[y][x] > 1 - 1e-9) if m[y][x] else (cov[y][x] < 1e-9) for y in range(N) for x in range(N))
        good = (not any(dfx.values()) and lr and tb and exact and min(q['ring'], q['meridian'], q['gap'], len(q['eq_rows'])) >= 1
                and q['stub'] >= 2 and q['lens'] >= 4 and q['crescent'] >= 2)
        ok &= good
        if verbose:
            print('  px-%-2d ring %d | meridian %d | lens %d | crescent %d | equator %d row(s) %s, stub %d, gap %d | '
                  'pole+neck %d | mark %d px wide | notches %d spurs %d diagonals %d | mirror L/R %s, T/B %s | '
                  'path = mask %s  %s' % (
                      n, q['ring'], q['meridian'], q['lens'], q['crescent'], len(q['eq_rows']),
                      '-'.join(map(str, (q['eq_rows'][0], q['eq_rows'][-1]))), q['stub'], q['gap'], q['pole_neck'],
                      q['mark_w'], len(dfx['notch']), len(dfx['spur']), len(dfx['diag']), 'yes' if lr else 'NO',
                      'yes' if tb else 'NO (rows %s)' % sorted(tb_rows), 'yes' if exact else 'NO', 'ok' if good else 'BAD'))
    return ok


# ====================== copied verbatim from ../final/build.py (shared wordmark: type, svg helpers, gradient)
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




# ------------------------------------------------------------------ minimum sizes (README "Mindestgrößen"): ONE rule
# D = mark diameter in DEVICE pixels (CSS px x devicePixelRatio). The master drawing needs every line and every gap
# (smallest: 4.64 grid units = equator, knock-out, meridian at the pole) to be >= 2 device px: then each of them owns at
# least one fully covered (or fully open) pixel row, wherever it falls on the pixel grid. 2 x 64 / 4.64 = 27.6 -> 28.
# Below 28 device px the 24 and 16 cuts take over (1:1 only). Every file's natural size is >= its own minimum.
MASTER_MIN_D = 28
PRINT_MIN_MM = 5.0              # print / PDF (master only): mark >= 5 mm -> smallest line / gap 0.36 mm
PRINT_SUB_CAP_MM = 1.2          # print: the stacked sub line's cap height >= 1.2 mm
NAV_D = 30                      # website navigation: mark 30 px (old nav logo) - master, D 30 >= 28
SUB_MIN_CAP = 8                 # stacked: the sub line's cap height >= 8 device px
AVATAR = 0.80                   # round avatars: mark = 80 % of the circle (clear ring of 10 % around the globe)
LOGO_NAT_W = 320                # natural width of logo-*.svg (D 31.3)
WM_NAT_W = 300                  # natural width of wordmark-*.svg (as in the sister system)
# the wordmark files are placed at the sister system's coordinates (baseline 360.49957 = its mark's optical centre),
# so both systems ship the identical wordmark outlines; build.py compares them with ../final/wordmark-*.svg
WM_REF_BASE = 360.4995653643761


def mm(v):
    return int(math.ceil(v - 1e-9))


def build_all(p=M):
    mark_d, mark_path, info = master_mark_d(p)
    H = MK1 - MK0
    out = {}
    # ---- mark
    m = 0.04 * H
    vb_mark = (MK0 - m, MK0 - m, H + 2 * m, H + 2 * m)
    out['mark.svg'] = svg(vb_mark, P(mark_d, SILVER), size=(64, 64))
    out['mark-light.svg'] = svg(vb_mark, P(mark_d, BLACK), size=(64, 64))
    # ---- app icons (512): tile with built-in corner radius + full-bleed square (iOS/Android round the corners)
    out['app-icon.svg'] = svg((0, 0, 512, 512), '<rect id="bg" width="512" height="512" rx="112" fill="#060606"/>' + P(mark_d, SILVER), size=(512, 512))
    out['app-icon-square.svg'] = svg((0, 0, 512, 512), '<rect id="bg" width="512" height="512" fill="#060606"/>' + P(mark_d, SILVER), size=(512, 512))
    # ---- round avatar: full-bleed square, the platform cuts the circle; mark = 80 % of the diameter
    side = H / AVATAR; a0 = MC - side / 2
    out['avatar-round.svg'] = svg((a0, a0, side, side), f'<rect id="bg" x="{f3(a0)}" y="{f3(a0)}" width="{f3(side)}" height="{f3(side)}" fill="#060606"/>'
                                  + P(mark_d, SILVER), size=(512, 512))
    # ---- pixel cuts: favicon tiles (dark tile) and the same drawings without the tile (16/24/32)
    fav_d = {}
    for n in sorted(pixelart.ART):
        d = path_to_d(px_path(n)); fav_d[n] = d
        out[f'favicon-{n}.svg'] = svg((0, 0, n, n), f'<rect id="bg" width="{n}" height="{n}" rx="{f3(FAV_RX[n])}" fill="#060606"/>'
                                      + P(d, SILVER), size=(n, n))
        if n in (16, 24, 32):
            out[f'mark-{n}.svg'] = svg((0, 0, n, n), P(d, SILVER), size=(n, n))
            out[f'mark-{n}-light.svg'] = svg((0, 0, n, n), P(d, BLACK), size=(n, n))
    out['favicon.svg'] = out['favicon-32.svg']          # vector favicon = the 32 px drawing (README)
    # ---- horizontal lockup: cap-height centre on the mark's area centroid (= the ring centre: the mark is symmetric)
    size = L['size']
    cap = size * CAP
    cx_, cy_, _ = geom.centroid(mark_geometry(p)[0])
    opt_dy = cy_ - 32.0
    base = MC + opt_dy * UNIT + cap / 2
    gap = L['gap_caps'] * cap
    wm = wordmark(size, MK1 + gap, base)
    x0 = MK0 - m; x1 = wm['xmax'] + m
    vb_logo = (x0, MK0 - m, x1 - x0, H + 2 * m)
    logo_min = mm(MASTER_MIN_D * vb_logo[2] / H)
    LOGO_NAT = by_w(vb_logo, max(LOGO_NAT_W, logo_min))
    out['logo-dark.svg'] = svg(vb_logo, P(mark_d, SILVER) + P(wm['jaga'], WHITE) + P(wm['glob'], SILVER), size=LOGO_NAT)
    out['logo-light.svg'] = svg(vb_logo, P(mark_d, BLACK) + P(wm['jaga'], BLACK) + P(wm['glob'], STEEL), size=LOGO_NAT)
    # ---- silver (screen only): ONE gradient, on GLOBAL only; the mark stays flat silver
    gb = wm['glob_b']
    out['logo-dark-silver.svg'] = svg(vb_logo, P(mark_d, SILVER) + P(wm['jaga'], WHITE) + P(wm['glob'], 'url(#sg)'),
                                      css_grad('sg', gb[0], gb[1], gb[2], gb[3]), size=LOGO_NAT)
    # ---- wordmark alone (shared with the sister system: same placement, same outlines)
    wr = wordmark(size, MK1 + gap, WM_REF_BASE)
    ink_h = wr['ymax'] - wr['ymin']
    mw = 0.04 * ink_h
    vb_wm = (wr['xmin'] - mw, wr['ymin'] - mw, wr['xmax'] - wr['xmin'] + 2 * mw, ink_h + 2 * mw)
    out['wordmark-dark.svg'] = svg(vb_wm, P(wr['jaga'], WHITE) + P(wr['glob'], SILVER), size=by_w(vb_wm, WM_NAT_W))
    out['wordmark-light.svg'] = svg(vb_wm, P(wr['jaga'], BLACK) + P(wr['glob'], STEEL), size=by_w(vb_wm, WM_NAT_W))
    wm_min = mm(MASTER_MIN_D * (cap / H) * vb_wm[2] / cap)      # same type size as the logo at its minimum
    # ---- stacked
    st = stacked(mark_d, p)
    out['stacked-dark.svg'] = st['make']('dark')
    out['stacked-light.svg'] = st['make']('light')
    mins = {'mark': mm(MASTER_MIN_D * vb_mark[2] / H), 'logo': logo_min, 'stacked': st['min_w'], 'wordmark': wm_min}
    meta = dict(opt_dy=opt_dy, size=size, cap=cap, gap=gap, base=base, vb_logo=vb_logo, vb_mark=vb_mark, vb_wm=vb_wm,
                wm=wm, mark_d=mark_d, mark_path=mark_path, info=info, stacked=st, fav_d=fav_d, mins=mins, logo_nat=LOGO_NAT)
    return out, meta


ST = dict(w_jaga=700, w_glob=800,   # 700 is the lead weight; only the small GLOBAL line is one step heavier
          # JAGA at the SAME size and weight as in the horizontal lockup: identical mark : type-stem relation
          gap_caps=0.50,         # mark -> JAGA (cap heights of JAGA)
          line_gap_caps=0.36,    # JAGA baseline -> GLOBAL cap top
          sub=True, sub_font=FONT_MONO_SB, sub_tracking=0.16,
          sub_gap_caps=0.40,     # GLOBAL baseline -> sub line cap top (cap heights of GLOBAL): close to GLOBAL
          overhang_caps=0.13)    # GLOBAL = JAGA width minus the J hook's overhang (the block reads justified)


def optical_edges(path, cap_top, base, cap, step=1.0):
    """optical left/right edge of a set line: per row (cap height) the leftmost / rightmost ink, each row capped at
    0.25 cap from the extreme (a J's empty upper left, an A's diagonal, an L's arm count only partly), averaged."""
    es = []
    for poly in geom.flatten(path, 0.5):
        for p0, p1 in zip(poly, poly[1:] + poly[:1]):
            if p0[1] != p1[1]: es.append((p0, p1))
    ls, rs = [], []
    y = cap_top + step / 2
    while y < base:
        xs = [x0 + (x1 - x0) * (y - y0) / (y1 - y0) for (x0, y0), (x1, y1) in es if (y0 - y) * (y1 - y) < 0]
        if xs: ls.append(min(xs)); rs.append(max(xs))
        y += step
    l0, r0 = min(ls), max(rs)
    L_ = sum(min(v, l0 + 0.25 * cap) for v in ls) / len(ls)
    R_ = sum(max(v, r0 - 0.25 * cap) for v in rs) / len(rs)
    return L_, R_



def stacked(mark_d, p):
    s1 = L['size']                                         # same JAGA as the horizontal lockup
    cap1 = s1 * CAP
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
    # every line is centred OPTICALLY on the mark axis (the J's open upper left, the A's diagonal, the L's arm ...)
    opt = {}
    def centred(word, font, size, base, kern=None):
        w0 = setword(word, font, size, t, 0, base, kern)
        oL, oR = optical_edges(w0['path'], base - size * CAP, base, size * CAP)
        dx = MC - (oL + oR) / 2
        w = setword(word, font, size, t, dx, base, kern)
        b = w['bounds']
        opt[word] = dict(ink_centre=(b[0] + b[2]) / 2 - MC, optical=(oL + oR) / 2 + dx - MC)
        return w
    jj = centred('JAGA', fj, s1, y1)
    gg = centred('GLOBAL', fg, s2, y2, KERN_GLOBAL)
    # sub line in JetBrains Mono SemiBold, justified to GLOBAL's optical width, centred on the mark axis
    txt = 'WEBDESIGN · NORDHORN'
    gL, gR = optical_edges(gg['path'], y2 - cap2, y2, cap2)
    w_blk = gR - gL
    ssz = 20.0
    for _ in range(6):
        sb = textpath(txt, ST['sub_font'], round(ssz, 4), ST['sub_tracking'])['bounds']
        ssz *= w_blk / (sb[2] - sb[0])
    ssz = round(ssz, 4)
    sub = textpath(txt, ST['sub_font'], ssz, ST['sub_tracking'])
    ys = y2 + ST['sub_gap_caps'] * cap2 + sub['capHeight']
    sub = textpath(txt, ST['sub_font'], ssz, ST['sub_tracking'], 0, ys)
    xs = MC - (sub['bounds'][0] + sub['bounds'][2]) / 2
    sub = textpath(txt, ST['sub_font'], ssz, ST['sub_tracking'], xs, ys)
    sub_d = sub['d']; bottom = ys
    sub_cap = sub['capHeight']
    sbb = geom.to_path(sub_d).bounds
    xmin = min(jj['bounds'][0], gg['bounds'][0], MK0, sbb[0]); xmax = max(jj['bounds'][2], gg['bounds'][2], MK1, sbb[2])
    Ht = bottom - MK0
    m = 0.04 * Ht
    # viewBox symmetric about the mark axis: whoever centres the SVG in a layout centres the logo correctly
    half = max(MC - xmin, xmax - MC) + m
    vb = (MC - half, MK0 - m, 2 * half, Ht + 2 * m)
    min_w = mm(max(MASTER_MIN_D * vb[2] / (MK1 - MK0), SUB_MIN_CAP * vb[2] / sub_cap))
    nat = by_w(vb, int(math.ceil(min_w / 10.0) * 10))       # natural size = minimum, rounded up to 10 px

    def make(mode):
        if mode == 'dark':     # sub line in silver (12.8 : 1 on #060606): carries "webdesign" on signs and vehicles
            b = P(mark_d, SILVER) + P(jj['d'], WHITE) + P(gg['d'], SILVER) + P(sub_d, SILVER)
        else:                  # mark + JAGA #060606, GLOBAL + sub line #6f7783 (same hierarchy as on dark)
            b = P(mark_d, BLACK) + P(jj['d'], BLACK) + P(gg['d'], STEEL) + P(sub_d, STEEL)
        return svg(vb, b, size=nat)
    return dict(make=make, s1=s1, s2=s2, cap1=cap1, cap2=cap2, ov=ov, vb=vb, sub=dict(size=ssz, cap=sub_cap), opt=opt,
                nat=nat, min_w=min_w, stem_jaga=STEMS[ST['w_jaga']] * s1, stem_glob=STEMS[ST['w_glob']] * s2,
                jaga_b=jj['bounds'], glob_b=gg['bounds'], jaga_g=jj['glyphs'], glob_g=gg['glyphs'], y1=y1, y2=y2,
                sub_b=sbb, ys=ys)


def write_all(out):
    for name, content in out.items():
        with open(os.path.join(HERE, name), 'w', encoding='utf-8') as fh:
            fh.write(content)
    print('wrote %d files: %s' % (len(out), ', '.join(sorted(out))))


def report(meta, p=M):
    ok = True
    cx, cy, area = geom.centroid(mark_geometry(p)[0])
    n = geom.count_segments(meta['mark_path'])
    print('  mark path: %d lines + %d cubics in %d contours, %d bytes | centroid %.3f / %.3f (centre 32/32)' % (
        n['lineTo'], n['curveTo'], len(list(meta['mark_path'].contours)), len(meta['mark_d']), cx, cy))
    s = meta['size']; st = meta['stacked']
    ring = p['ring'] * UNIT; mer = p['mer_w'] * UNIT
    rh = ring / (STEMS[700] * s); rs = ring / st['stem_jaga']
    print('  horizontal: font %.1f, cap %.1f, mark/cap %.3f, gap/cap %.2f | ring %.1f, meridian %.1f, type stem %.1f'
          ' -> ring/stem %.3f, meridian/stem %.3f' % (s, meta['cap'], 320 / meta['cap'], meta['gap'] / meta['cap'],
                                                      ring, mer, STEMS[700] * s, rh, mer / (STEMS[700] * s)))
    print('  stacked: JAGA %d @ %.1f (cap %.1f, stem %.1f) | GLOBAL %d @ %.1f (cap %.1f, stem %.1f) | overhang %.1f |'
          ' sub %.2f (cap %.1f) | ring/JAGA-stem %.3f | viewBox %s' % (
              ST['w_jaga'], st['s1'], st['cap1'], st['stem_jaga'], ST['w_glob'], st['s2'], st['cap2'], st['stem_glob'],
              st['ov'], st['sub']['size'], st['sub']['cap'], rs, ' '.join(f3(v) for v in st['vb'])))
    wok = abs(rh / rs - 1) <= 0.05 and (rh - 1) * (rs - 1) > 0
    ok &= wok
    print('  weight mark : type  horizontal %.3f | stacked %.3f -> %s (same side of 1, <= 5 %% apart)' % (rh, rs, 'ok' if wok else 'BAD'))
    print('  stacked optical centring (ink centre - axis): JAGA %+.1f, GLOBAL %+.1f units (optical centre on the axis)' % (
        st['opt']['JAGA']['ink_centre'], st['opt']['GLOBAL']['ink_centre']))
    # sub line: part of the name block (gap to GLOBAL < gap JAGA -> GLOBAL), strong enough for signs
    g_sub = st['sub_b'][1] - st['y2']; g_jg = (st['y2'] - st['cap2']) - st['y1']
    print('  stacked gaps: JAGA -> GLOBAL %.1f, GLOBAL -> sub %.1f (%.2f x) | sub cap = %.2f x GLOBAL cap' % (
        g_jg, g_sub, g_sub / g_jg, st['sub']['cap'] / st['cap2']))
    mn = meta['mins']; vb = meta['vb_logo']; H = MK1 - MK0
    print('  minimum sizes (D = mark diameter in device px, master >= %d): mark.svg %d px | logo %d px wide | '
          'stacked %d px wide (sub cap %.1f px) | wordmark %d px wide' % (
              MASTER_MIN_D, mn['mark'], mn['logo'], mn['stacked'], mn['stacked'] * st['sub']['cap'] / st['vb'][2], mn['wordmark']))
    print('  natural sizes: logo %s (D %.1f) | stacked %s (D %.1f) | nav: logo at D %d = %.1f x %.1f px' % (
        'x'.join(f3(v) for v in meta['logo_nat']), meta['logo_nat'][0] * H / vb[2], 'x'.join(f3(v) for v in st['nat']),
        st['nat'][0] * H / st['vb'][2], NAV_D, NAV_D * vb[2] / H, NAV_D * vb[3] / H))
    print('  print (master only): mark >= %.0f mm -> logo >= %.1f mm wide, smallest line %.2f mm | stacked >= %.1f mm wide '
          '(sub cap >= %.1f mm; mark then %.1f mm)' % (
              PRINT_MIN_MM, PRINT_MIN_MM * vb[2] / H, PRINT_MIN_MM * p['eq_w'] / 64,
              max(PRINT_MIN_MM * st['vb'][2] / H, PRINT_SUB_CAP_MM * st['vb'][2] / st['sub']['cap']), PRINT_SUB_CAP_MM,
              max(PRINT_MIN_MM * st['vb'][2] / H, PRINT_SUB_CAP_MM * st['vb'][2] / st['sub']['cap']) * H / st['vb'][2]))
    print('  clear space = 1/2 mark height = %.0f master units | at the nav (D %d): %.0f px' % (H / 2, NAV_D, NAV_D / 2))
    # optical letter spacing (horizontal lockup and stacked)
    wm = meta['wm']; base = meta['base']; cap = meta['cap']
    for name, gl, b, c in (('JAGA', wm['jaga_g'], base, cap), ('GLOBAL', wm['glob_g'], base, cap),
                           ('stacked GLOBAL', st['glob_g'], st['y2'], st['cap2'])):
        sp = optical_spacing(gl, b - c, b, c)
        mean = sum(v for _, v, _ in sp) / len(sp)
        dev = max(abs(v / mean - 1) for _, v, _ in sp)
        print('  spacing %-15s ' % name + '  '.join('%s %.1f' % (k, v) for k, v, mn_ in sp) +
              '  | mean %.1f, max deviation %.1f %%' % (mean, 100 * dev))
        if 'GLOBAL' in name and dev > 0.06:
            ok = False; print('    -> GLOBAL pairs not within +-6 % of their mean')
    # gradient: never lighter than JAGA, never darker than the flat mark, ends at the flat silver
    hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    lo, hi = hexrgb(SILVER), hexrgb(WHITE)
    gok = all(all(a <= v <= b for a, v, b in zip(lo, hexrgb(c), hi)) for _, c in GRAD_STOPS) and GRAD_STOPS[-1][1] == SILVER \
        and GRAD_STOPS[0][1] == SILVER
    ok &= gok
    print('  gradient stops %s: between silver and JAGA white in every channel, starts/ends at silver -> %s' % (
        ' / '.join('%s %s' % (o, c) for o, c in GRAD_STOPS), 'ok' if gok else 'BAD'))
    return ok


def contour_check(meta):
    """after the union every glyph must have exactly its natural contours (A = outline + counter, B = 3 ...)"""
    ok = True; msg = []
    for name, gl in (('JAGA', meta['wm']['jaga_g']), ('GLOBAL', meta['wm']['glob_g']),
                     ('st-JAGA', meta['stacked']['jaga_g']), ('st-GLOBAL', meta['stacked']['glob_g'])):
        for g in gl:
            n = len(list(g['path'].contours))
            if n != GLYPH_CONTOURS[g['char']]:
                ok = False; msg.append('%s %s has %d contours' % (name, g['char'], n))
    for k, gl in (('jaga', meta['wm']['jaga_g']), ('glob', meta['wm']['glob_g'])):
        n = len(list(geom.to_path(meta['wm'][k]).contours)); want = sum(GLYPH_CONTOURS[g['char']] for g in gl)
        if n != want: ok = False; msg.append('%s path has %d contours, expected %d' % (k, n, want))
    # the mark: 4 contours (disc + 3 counters)
    nm = len(list(meta['mark_path'].contours))
    if nm != 4: ok = False; msg.append('mark has %d contours' % nm)
    print('  contours (J/G/L 1, A/O 2, B 3, mark 4):', 'ok' if ok else 'BAD ' + '; '.join(msg))
    return ok


LOGO_FILES = ['logo-dark', 'logo-light', 'logo-dark-silver', 'stacked-dark', 'stacked-light', 'mark', 'mark-light',
              'wordmark-dark', 'wordmark-light', 'app-icon', 'app-icon-square', 'avatar-round']
FAV_FILES = ['favicon', 'favicon-16', 'favicon-24', 'favicon-32', 'favicon-48',
             'mark-16', 'mark-16-light', 'mark-24', 'mark-24-light', 'mark-32', 'mark-32-light']
ALL_FILES = LOGO_FILES + FAV_FILES


def px_render_check(name, n, alpha, red):
    """pixel cut rendered at n px, scale 1: every pixel exactly as the mask (alpha 0/255, silver 201 or black 6 on the
    mark, tile 6 elsewhere). Partial pixels are only allowed in the tile's rounded corners."""
    m = px_mask(n); bad = 0
    tile = name.startswith('favicon')
    ink = 6 if name.endswith('-light.svg') else 201
    rx = math.ceil(FAV_RX[n])
    for y in range(n):
        for x in range(n):
            a = alpha[y * n + x]; r = red[y * n + x]
            if m[y][x]:
                good = a == 255 and r == ink
            elif tile:
                corner = (x < rx or x >= n - rx) and (y < rx or y >= n - rx)
                good = (a == 255 and r == 6) or corner
            else:
                good = a == 0
            bad += not good
    return bad


def natural_size(s):
    w = re.search(r'<svg[^>]*\swidth="([\d.]+)"', s); h = re.search(r'<svg[^>]*\sheight="([\d.]+)"', s)
    return (float(w.group(1)), float(h.group(1))) if w and h else None


def file_min(n, mins):
    """minimum natural width (px) of a file"""
    if re.match(r'(favicon|mark)-(\d+)', n): return int(re.match(r'(?:favicon|mark)-(\d+)', n).group(1))
    if n.startswith('mark') or n.startswith('mark-light'): return mins['mark']
    if n.startswith('logo'): return mins['logo']
    if n.startswith('stacked'): return mins['stacked']
    if n.startswith('wordmark'): return mins['wordmark']
    return 0


def checks(files=None, render=True, mins=None):
    """same mark path in every master file, svgcheck clean, fill-only, colour whitelist, width/height >= minimum,
    3 decimals, no tiny segments + render tests: nonzero == evenodd, pixel cuts exactly as their masks"""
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
        ok_fills = allowed | ({'#000000', '#ffffff'} if '/mono/' in r['file'] else set())
        bad = [f for f in fills if f not in ok_fills and not f.startswith('url(')]
        if n != 'logo-dark-silver.svg' and (grad or any(f.startswith('url(') for f in fills)): bad.append('gradient')
        if n == 'logo-dark-silver.svg' and grad != {c for _, c in GRAD_STOPS}: bad.append('gradient stops')
        pixel = n.startswith('favicon') or re.match(r'mark-\d+', n)
        has_mark = not n.startswith('wordmark') and not pixel
        same = (ref in s) if has_mark else True
        if re.findall(r'\d\.\d{4,}', s): bad.append('>3 decimals')
        if r['warnings']: bad += [w for w in r['warnings'] if 'gradient' not in w or n != 'logo-dark-silver.svg']
        nat = natural_size(s)
        if not nat: bad.append('no width/height')
        elif mins and nat[0] + 1e-6 < file_min(n, mins): bad.append('natural size %s < minimum %d' % (nat[0], file_min(n, mins)))
        flag = not r['errors'] and r['stroke_attrs'] == 0 and r['transforms'] == 0 and not bad and same
        ok &= flag
        print('  %-24s %s errors=%d strokes=%d transforms=%d size=%s fills=%s %s%s' % (
            n, 'OK ' if flag else 'BAD', len(r['errors']), r['stroke_attrs'], r['transforms'],
            'x'.join(f3(v) for v in nat) if nat else '-', sorted(fills),
            'mark=identical' if has_mark and same else ('pixel cut' if pixel else ''), (' bad=' + str(bad)) if bad else ''))
    t = geom.to_path(ref)
    short = [(v, pts) for segs in geom.segments(t) for v, pts in segs
             if (math.dist(pts[0], pts[-1]) if v == 'lineTo' else sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))) < 0.5]
    print('  master path segments < 0.5 units: %d' % len(short))
    ok &= not short
    fv = [f for f in files if os.path.basename(f) in ('favicon.svg', 'favicon-32.svg')]
    if len(fv) == 2:
        same32 = open(fv[0]).read() == open(fv[1]).read()
        print('  favicon.svg == favicon-32.svg:', 'yes' if same32 else 'NO'); ok &= same32
    if render:
        rr = subprocess.run(['node', os.path.join(HERE, 'check_render.js')] + files, capture_output=True, text=True)
        if rr.returncode == 2: print(rr.stderr[-2000:]); return False
        for line in rr.stdout.splitlines():
            r = json.loads(line); n = os.path.basename(r['file'])
            msg = '  %-24s nonzero vs evenodd @%dx%d: %d px differ' % (n, r['w'], r['h'], r['diff'])
            good = r['diff'] == 0
            if r.get('n'):
                part = px_render_check(n, r['n'], r['alpha'], r['red'])
                msg += ' | 1:1 at %d px: %d pixels differ from the mask (half-covered or wrong)' % (r['n'], part)
                good &= part == 0
            ok &= good
            print(msg + ('' if good else '  <- BAD'))
    print('checks:', 'all OK' if ok else 'FAILED')
    return ok


def small_size_test(mark_d, info, p=M):
    """the master at D = 28 (minimum) and 30 (nav), each at 4 sub-pixel phases, rendered with scale 1: through the
    equator row, through a stub and through the lens, every line and every gap must own at least one fully covered
    (alpha >= 250) or fully open (<= 5) pixel. Expected solid sequences (0 = open, 1 = ink):
      equator row  0 1 0 1 0 1 0 1 0   (outside | ring+stub | gap | meridian | lens | meridian | gap | stub+ring | outside)
      stub column  0 1 0 1 0 1 0       (outside | ring | crescent | stub | crescent | ring | outside)
      lens column  0 1 0 1 0           (outside | pole | lens | pole | outside)"""
    tmp = os.path.join(HERE, 'work', 'smalltest')
    os.makedirs(tmp, exist_ok=True)
    jobs = []
    for D in (MASTER_MIN_D, NAV_D):
        for ph in (0.0, 0.25, 0.5, 0.75):
            n = D + 3
            k = 320.0 / D
            d = os.path.join(tmp, 'D%d-p%d' % (D, int(ph * 100)))
            os.makedirs(d, exist_ok=True)
            f = os.path.join(d, 'mark-%d.svg' % n)
            with open(f, 'w') as fh:
                fh.write(svg((MK0 - (1 + ph) * k, MK0 - (1 + ph) * k, n * k, n * k), P(mark_d, BLACK), size=(n, n)))
            jobs.append((D, ph, n, f))
    rr = subprocess.run(['node', os.path.join(HERE, 'check_render.js')] + [j[3] for j in jobs], capture_output=True, text=True)
    res = {json.loads(l)['file']: json.loads(l) for l in rr.stdout.splitlines()}
    e = p['eq_w']; stub_mid = (info['A'][0] + info['x_end']) / 2
    ok = True; lines = []
    for D, ph, n, f in jobs:
        a = res[f]['alpha']; o = 1 + ph; s = D / 64.0
        cls = lambda v: 1 if v >= 250 else (0 if v <= 5 else None)
        def solid(vals):
            out = []
            for v in vals:
                c = cls(v)
                if c is None or (out and out[-1] == c): continue
                out.append(c)
            return out
        top = o + s * (32 - e / 2); bot = o + s * (32 + e / 2)
        rows = [y for y in range(n) if y >= top - 1e-9 and y + 1 <= bot + 1e-9]
        row = solid([a[rows[0] * n + x] for x in range(n)]) if rows else []
        xs = int(o + s * stub_mid); xc = int(o + s * 32)
        col = solid([a[y * n + xs] for y in range(n)]); colc = solid([a[y * n + xc] for y in range(n)])
        good = row == [0, 1, 0, 1, 0, 1, 0, 1, 0] and col == [0, 1, 0, 1, 0, 1, 0] and colc == [0, 1, 0, 1, 0]
        ok &= good
        lines.append('D%d/%.2f %s' % (D, ph, 'ok' if good else 'BAD(row %s col %s lens %s)' % (row, col, colc)))
    print('  master at small sizes (every line and gap owns a full pixel): ' + ', '.join(lines))
    return ok


def wordmark_identity():
    """both systems ship the same wordmark: outlines (path data) and placement identical to ../final/wordmark-*.svg;
    wordmark-dark is byte-identical (same colours); wordmark-light differs only in GLOBAL's colour (light scheme)"""
    ok = True; msg = []
    for v in ('dark', 'light'):
        a = os.path.join(HERE, 'wordmark-%s.svg' % v); b = os.path.join(SISTER, 'wordmark-%s.svg' % v)
        if not os.path.exists(b): msg.append('%s: sister file missing (not compared)' % v); continue
        sa, sb = open(a).read(), open(b).read()
        da = re.findall(r' d="([^"]+)"', sa); db = re.findall(r' d="([^"]+)"', sb)
        va = re.search(r'viewBox="[^"]+"', sa).group(0); vb = re.search(r'viewBox="[^"]+"', sb).group(0)
        same_d = da == db and va == vb
        ok &= same_d
        msg.append('%s: outlines+viewBox %s, bytes %s' % (v, 'identical' if same_d else 'DIFFER', 'identical' if sa == sb else
                                                          'differ (fills %s vs %s)' % (sorted(set(re.findall(r'fill="([^"]+)"', sa))),
                                                                                       sorted(set(re.findall(r'fill="([^"]+)"', sb))))))
    print('  wordmark vs ../final: ' + ' | '.join(msg))
    return ok


def build_sheet():
    base = os.path.join(HERE, 'work', 'sheet-base.png')
    subprocess.run(['node', TOOLS + '/sheet.js', HERE, base], check=True, capture_output=True)
    subprocess.run(['node', os.path.join(HERE, 'sheet_extra.js'), HERE, os.path.join(HERE, 'sheet.png'), base], check=True)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--check':          # check other files (e.g. the package)
        sys.exit(0 if checks(sys.argv[2:], mins=build_all()[1]['mins']) else 1)
    gap_ok, _ = measure()
    print('pixel cuts (pixelart.py):')
    px_ok = measure_px()
    if not (gap_ok and px_ok):
        sys.exit('ABORT: a measurement is out of range - nothing written')
    out, meta = build_all()
    write_all(out)
    print('report:')
    sp_ok = report(meta)
    c_ok = contour_check(meta)
    w_ok = wordmark_identity()
    if not sp_ok:
        sys.exit('ABORT: report check failed')
    if '--quick' not in sys.argv:
        ok = checks(mins=meta['mins'])
        ok &= small_size_test(meta['mark_d'], meta['info'])
        if '--nosheet' not in sys.argv:
            build_sheet()
        sys.exit(0 if (ok and sp_ok and c_ok and w_ok) else 1)
