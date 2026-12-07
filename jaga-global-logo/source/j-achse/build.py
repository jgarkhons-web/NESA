#!/usr/bin/env python3
"""JAGA Global - final logo system ("J-Achse": equator centred on the J axis, nav lockup with a hinted 30 px mark,
whole-pixel cuts without notches, one minimum-size rule for screen and one for print, one mark : type relation in both
lockups). Technical documentation: KONSTRUKTION.md (README.md is the owner's guide).

    python build.py            -> writes all masters into this folder, then measures + checks
    python build.py --quick    -> masters + measurement only (no render tests)
    python build.py --check a.svg ...   -> checks other files (e.g. the package)
    python build.py --sizes    -> minimum sizes (screen + print) as JSON (used by package_extra.sh)

Needs: a python with skia-pathops + fonttools (e.g. a venv), system python3 with fonttools for werkzeuge/textpath.py,
node + playwright for the render tests (check_render.js).
Paths (no absolute paths in this file): JAGA_TOOLS = shared tools (textpath.py, svgcheck.py), default ../werkzeuge,
else ../../tools; JAGA_FONTS = folder with InterTight-*.ttf, default ../fonts/ttf, ../../fonts/ttf or <tools>/../fonts/ttf.

Construction unit: the mark is drawn on a 64-unit grid (H = 64 = outer diameter of the ring) and placed into ONE
master coordinate system (the 512 app-icon space, 1 unit = 5, mark from 96 to 416). Every logo file uses the
identical mark path string; files differ only in viewBox, colour and the surrounding type (logo-nav-*-2x.svg: the same
path scaled 30/320 into the nav box).
The mark is built from real primitives (jmark.py): circle/ellipse quarters, straight lines, one cubic per bowl
quarter - no sampled curves. Fill-only, no strokes, no transforms, no text. Boolean union via skia-pathops.
The pixel cuts (16/24/32/48 px + the 30 px nav mark) are separate drawings of the same construction on whole pixels.
Every type path is boolean-unioned (no overlapping contours: nonzero and evenodd render identically).
"""
import sys, os, re, json, math, subprocess, functools

HERE = os.path.dirname(os.path.abspath(__file__))


def _find_dir(env, cands, need):
    """folder from the environment variable `env`, else the first candidate that contains `need`"""
    v = os.environ.get(env)
    if v:
        if not os.path.isfile(os.path.join(v, need)):
            sys.exit(f'build.py: {env}={v} enthält kein {need}')
        return os.path.abspath(v)
    for c in cands:
        if os.path.isfile(os.path.join(c, need)):
            return os.path.abspath(c)
    sys.exit(f'build.py: {need} nicht gefunden (gesucht: {", ".join(cands)}). Ordner mit {env}=... angeben.')


TOOLS = _find_dir('JAGA_TOOLS', [os.path.join(HERE, '..', 'werkzeuge'), os.path.join(HERE, '..', '..', 'tools')], 'textpath.py')
FONT_DIR = _find_dir('JAGA_FONTS', [os.path.join(HERE, '..', 'fonts', 'ttf'), os.path.join(HERE, '..', '..', 'fonts', 'ttf'),
                                    os.path.join(TOOLS, '..', 'fonts', 'ttf')], 'InterTight-700.ttf')
sys.path.insert(0, HERE)
import pathops                                    # noqa: E402
import geom                                       # noqa: E402
import jmark                                      # noqa: E402
from geom import path_to_d, f3                    # noqa: E402

FONTS = {w: os.path.join(FONT_DIR, f'InterTight-{w}.ttf') for w in (600, 700, 800)}
FONT = FONTS[700]
FONT_MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'
FONT_MONO_SB = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-SemiBold.ttf'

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
    # equator = lower half of an ellipse (a latitude seen slightly from above), CENTRED ON THE J AXIS (x 37 = master
    # 281), not on the ring centre: the lowest point lies behind the stem, both knock-out ends sit at the same height,
    # and the right stub is the mirror image of the left arm's inner part (one latitude, interrupted by the J).
    eq_rx=32.0,                # half axis = sphere radius R
    eq_end_y=31.0,             # centreline height at both knock-out ends
    eq_ring_y=25.5,            # centreline height where the left arm meets the ring's inner edge
    eq_t=SV * HC,              # equator thickness 34.1 (vertical) = bowl bottom = ring poles
    eq_gap=7.0,                # knock-out: equator stops 7 units (35 master) before the stem, both sides
    right_stub=True,
)


def _equator_on_axis(p):
    """eq_cx = J axis; eq_ry / eq_cy from the two prescribed centreline heights (knock-out end, left ring edge)"""
    ax = p['stem_r'] - p['line'] / 2
    d_end = p['line'] / 2 + p['eq_gap']                      # axis -> knock-out end (both sides)
    d_ring = ax - (p['cx'] - (p['R'] - p['ring']))          # axis -> ring inner edge, left
    s = lambda d: math.sqrt(1 - (d / p['eq_rx']) ** 2)
    ry = (p['eq_end_y'] - p['eq_ring_y']) / (s(d_end) - s(d_ring))
    p.update(eq_cx=ax, eq_ry=ry, eq_cy=p['eq_end_y'] - ry * s(d_end))
    return p


_equator_on_axis(M)
GAP_MIN = 4.5                  # every gap >= 4.5 grid units = 22.5 master (~H/14); build aborts below
LINE_MIN = 64 / 16             # briefing rule 4: every line >= H/16
UNIT = 5.0                     # master units per grid unit (64 * 5 = 320 = 62.5 % of the 512 app icon)
ORIGIN = 96.0                  # grid (0,0) in master coordinates -> mark centred in the 512 icon

# ------------------------------------------------------------------ pixel cuts (px units, every straight edge on whole px)
# N tile size, R outer radius (mark = 2R), ring/pole widths, eq_t equator rows, eq_gap knock-out columns.
# J 'poly' = pixel_j (stem sx0..sx1, hook hx0..hx1, bottom rows by0..by1, terminal top), J 'curve' = jmark.j_path in px.
FAV = {
    # 16 px: ring 2 / pole 2 (whole pixels, no half rows), J in 2-px strokes (as strong as the ring), corners of the bowl
    # cut as whole pixels (sq) and the bowl bottom on row 10 -> every J pixel has a clean 1-px border, also diagonally
    # (no corner touches the ring). Equator one row, flat, only on the left, NO right stub: a bar on both sides of the
    # stem would read as a struck-through J (currency sign) at this size.
    16: dict(N=16, R=7, ring=2, pole=2, eq_t=1, eq_gap=2, eq_dy=-1.0, right_stub=False, J='poly',
             j=dict(sx0=9, sx1=11, hx0=5, hx1=7, by0=10, by1=11, term=8, stem_top=2, ch=1, chs=1, sq=True)),
    24: dict(N=24, R=11, ring=3, pole=2, eq_t=2, eq_gap=2, eq_dy=-0.5, right_stub=True, J='poly',
             j=dict(sx0=12, sx1=15, hx0=7, hx1=9, by0=16, by1=18, term=14, stem_top=3, ch=2, chs=1)),
    32: dict(N=32, R=14, ring=3, pole=3, eq_t=3, eq_gap=3, right_stub=True, J='curve',
             j=dict(line=3, wb=3, stem_r=20, stem_top=4, bowl_w=11, bowl_y=19, lead=0.5, bowl_bottom=24,
                    k_out=0.615, k_in=0.645, term_y=19, hook_w=3)),
    48: dict(N=48, R=21, ring=5, pole=4, eq_t=4, eq_gap=5, right_stub=True, J='curve',
             j=dict(line=5, wb=4, stem_r=30, stem_top=5, bowl_w=16, bowl_y=28, lead=0.5, bowl_bottom=36,
                    k_out=0.615, k_in=0.645, term_y=28, hook_w=5)),
}
# website navigation: the mark at exactly 30 px (R 15, centre on a whole pixel), drawn like the 32 cut: ring/pole 3,
# J 3 px, equator 3 rows, knock-outs 3 px. Only used inside logo-nav-*.svg (mark at x/y 1..31 of a 32 px tall file).
NAV = dict(N=30, R=15, ring=3, pole=3, eq_t=3, eq_gap=3, right_stub=True, J='curve',
           j=dict(line=3, wb=3, stem_r=19, stem_top=3, bowl_w=11, bowl_y=18, lead=0.5, bowl_bottom=24,
                  k_out=0.615, k_in=0.645, term_y=18, hook_w=3))
FAV_RX = {16: 3, 24: 4.5, 32: 6, 48: 9}             # tile corner radius (= 3/16 of the tile)
FAV_MIN = {16: 1.0, 24: 1.5, 32: 1.75, 48: 2.6, 30: 1.75}   # smallest allowed gap per cut (px, measured incl. diagonals)
# bowl/hook <-> ring: >= 1.35 px also at 16 px - a corner pixel of the J must not touch a ring pixel diagonally
# (a 1-px diagonal gap needs ~1.41; 1.35 leaves only a faint AA trace of the round ring, checked in the raster)
FAV_RING_MIN = {16: 1.35, 24: 1.5, 32: 1.75, 48: 2.6, 30: 1.75}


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
        print('  equator: centred on the J axis x %.1f (master %.1f), rx %.1f ry %.2f | lowest point y %.2f behind the stem | '
              'visible left arm sags %.2f grid below its chord (chord %.1f deg)' % (
                  p['eq_cx'], ORIGIN + UNIT * p['eq_cx'], p['eq_rx'], p['eq_ry'], p['eq_cy'] + p['eq_ry'], sag, ang))
    ji = jmark.parts(p)['ji']
    yl = jmark.eq_centre_y(p, ji['sl'] - p['eq_gap']); yr = jmark.eq_centre_y(p, ji['sr'] + p['eq_gap'])
    x_r1 = p['cx'] + (p['R'] - p['ring'])
    stub_len = x_r1 - (ji['sr'] + p['eq_gap']); stub_rise = yr - jmark.eq_centre_y(p, x_r1)
    step_ok = abs(yl - yr) * UNIT < 0.01
    ok &= step_ok
    if verbose:
        print('  knock-out ends: left arm y %.2f, right stub y %.2f -> step %.2f master units %s | right stub: %.1f long '
              '(%.2f x the equator), rises %.2f towards the ring (%.1f deg) = mirror image of the left arm\'s inner part' % (
                  yl, yr, (yl - yr) * UNIT, 'ok' if step_ok else 'BAD', stub_len, stub_len / p['eq_t'], stub_rise,
                  math.degrees(math.atan2(stub_rise, stub_len))))
    return ok, rows


def fav_cut(n):
    return jmark.pixel_cut(M, NAV if n == 30 else FAV[n])


def raster_cov(g, N, W=None):
    """exact coverage (0..1) of every pixel of an N x N (or W x N) raster by the path g (pathops intersection)"""
    W = W or N
    return [[pathops.op(geom.rect_path(x, y, x + 1, y + 1), g, pathops.PathOp.INTERSECTION).area for x in range(W)]
            for y in range(N)]


def notch_count(cov, y0, y1):
    """notches (Kerben) at the underside of the equator: a run of 1-2 empty pixels in a row, walled in left and right
    by filled pixels, with filled pixels directly above every pixel of the run (rows y0..y1)"""
    N = len(cov); W = len(cov[0]); n = 0
    on = lambda x, y: 0 <= x < W and 0 <= y < N and cov[y][x] >= 0.5
    for y in range(max(1, y0), min(N, y1)):
        x = 0
        while x < W:
            if on(x, y): x += 1; continue
            x1 = x
            while x1 < W and not on(x1, y): x1 += 1
            if 1 <= x1 - x <= 2 and on(x - 1, y) and on(x1, y) and all(on(c, y - 1) for c in range(x, x1)):
                n += 1
            x = x1
    return n


def diag_touch(cov_j, cov_ring, y_from):
    """J pixels below the equator (rows >= y_from) with a ring pixel (coverage > 0.15) among their 8 neighbours"""
    N = len(cov_j); W = len(cov_j[0]); n = 0
    for y in range(y_from, N):
        for x in range(W):
            if cov_j[y][x] < 0.5: continue
            if any(0 <= x + dx < W and 0 <= y + dy < N and cov_ring[y + dy][x + dx] > 0.15 and cov_j[y + dy][x + dx] < 0.5
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                n += 1
    return n


def measure_fav(verbose=True):
    """pixel cuts (+ the 30 px nav cut): every gap (incl. diagonals) in px; whole-pixel parameters; notches under the
    equator (must be 0); J pixels touching the ring (also diagonally) below the equator (must be 0); same rows at
    both knock-outs (left arm end = right stub start)"""
    ok = True
    for n in list(FAV) + [30]:
        s = NAV if n == 30 else FAV[n]
        g, q = fav_cut(n)
        r = jmark.clearances_of(q, q['ji']['sl'], q['ji']['sr'], q['ji']['boti'], s['R'] / 32)
        mn = min(v[0] for v in r.values())
        whole = all(float(s[k]).is_integer() for k in ('ring', 'pole', 'eq_t', 'eq_gap', 'R'))
        N = s['N']
        rows = [rr[1] for rr in q['rects']] + [rr[3] for rr in q['rects']]
        notches = notch_count(raster_cov(g, N), int(min(rows)) - 1, int(max(rows)) + 2)
        touch = diag_touch(raster_cov(q['j'], N), raster_cov(q['ring'], N), int(max(rows)) + 1)
        left_end = [rr for rr in q['rects'] if rr[2] <= q['ji']['sl']][-1]
        right_start = [rr for rr in q['rects'] if rr[0] >= q['ji']['sr']]
        same_rows = not right_start or (right_start[0][1], right_start[0][3]) == (left_end[1], left_end[3])
        good = (mn >= FAV_MIN[n] - 1e-6 and r['bowl/hook <-> ring'][0] >= FAV_RING_MIN[n] - 1e-6 and whole
                and notches == 0 and touch == 0 and same_rows)
        ok &= good
        if verbose:
            print('  %s-%d: ' % ('nav' if n == 30 else 'favicon', n) + ', '.join('%s %.2f' % (k.split(' (')[0], v[0]) for k, v in r.items()) +
                  ' px -> min %.2f | whole px %s | notches %d | J-ring contacts %d | knock-out rows %s %s' % (
                      mn, 'yes' if whole else 'NO', notches, touch,
                      'equal' if right_start and same_rows else ('(no stub)' if not right_start else 'DIFFER'),
                      'ok' if good else 'BAD'))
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


# ------------------------------------------------------------------ minimum sizes (README "Mindestgrößen")
# SCREEN: the master drawing needs a mark diameter D >= 40 device pixels (below, knock-outs and equator turn grey).
# The logo files (logo-*, stacked-*, mark*, wordmark-*) have their minimum size as natural size (width/height): they
# open at the smallest allowed size. App icon and avatar open at 512 (icon size), their minimum is lower.
# PRINT: from the smallest gap of every file (druckmass.py: ink spread = dilation, first topology change), see print_sizes().
MASTER_MIN_D = 40               # device px
MARK_MIN = 44                   # mark*.svg edge (mark = 320/345.6 of it -> D 40.7) = natural size
LOGO_MIN_W = 410                # logo-*.svg width (D = 0.0978 x width -> 40.1) = natural size
ST_MIN_W = 240                  # stacked-*.svg width (sub line cap >= 10 px) = natural size
WORDMARK_MIN_W = 160            # wordmark-*.svg width: no mark -> type rule, cap height 12.1 px (= 16 px UI text) = natural size
APP_MIN = 64                    # app-icon*.svg edge (mark 62.5 % -> D 40); below: the favicon cuts
AVATAR = 0.86                   # round avatar + profile pictures: mark = 86 % of the circle (see AVATAR below)
AVATAR_MIN = 47                 # avatar-round.svg edge (mark 86 % -> D 40.4)


def min_sizes():
    """the minimum display sizes in CSS px at DPR 1 (README "Mindestgrößen") as one dict: the single source for
    package_extra.sh (package_fix.py rewrites index.html, brandsheet_local.js the overview, package_check.js measures)"""
    nv = nav_lockup(master_mark_d(M)[0])
    return dict(master_min_d=MASTER_MIN_D, mark=MARK_MIN, logo=LOGO_MIN_W, stacked=ST_MIN_W, wordmark=WORDMARK_MIN_W,
                app_icon=APP_MIN, avatar=AVATAR_MIN, avatar_ratio=AVATAR, nav=[nv['W'], nv['H']],
                pixel_cuts=sorted(n for n in FAV if n != 30), print=print_sizes())


def print_sizes():
    """smallest print widths in mm (rounded UP to whole mm) per file family and process, from druckmass.py
    (smallest gap of the file >= 0.30 mm offset/digital, 0.40 mm stamp, 1.00 mm cut vinyl / sign)"""
    import druckmass
    r = druckmass.run()
    fam = {'mark': 'mark-light.svg', 'logo': 'logo-light.svg', 'stacked': 'stacked-light.svg', 'wordmark': 'wordmark-light.svg'}
    out = {k: {proc: math.ceil(mm - 1e-9) for proc, mm in r[f]['min_width_mm'].items()} for k, f in fam.items()}
    out['gap_mm'] = druckmass.GAP_MM
    out['mark_D_mm'] = r['mark-light.svg']['min_D_mm']['print']                      # ring diameter at the print minimum
    out['gap_per_D'] = round(r['mark-light.svg']['elements']['Marke'] / druckmass.MARK_D, 4)
    return out

# round avatars (profile pictures, avatar-round.svg): mark = 86 % of the circle. The platforms cut a circle; the dark
# margin between ring and cut (7 % of the diameter) stays wider than the smallest gap of the mark (6.4 %), so the ring does
# not merge with the edge, and the mark is as large as possible: at 49 px (WhatsApp chat list, DPR 1) D = 42 px >= 40.
# (79 % before: D 38.7 at 49 px, the J looked small in the chat list.)


def build_all(p=M):
    mark_d, mark_path, q = master_mark_d(p)
    H = MK1 - MK0
    out = {}
    # ---- mark
    m = 0.04 * H
    vb_mark = (MK0 - m, MK0 - m, H + 2 * m, H + 2 * m)
    out['mark.svg'] = svg(vb_mark, P(mark_d, SILVER), size=(MARK_MIN, MARK_MIN))   # natural size = minimum size
    out['mark-light.svg'] = svg(vb_mark, P(mark_d, BLACK), size=(MARK_MIN, MARK_MIN))
    # ---- app icons (512): with built-in corner radius (tiles) and full-bleed square (iOS/Android round the corners
    #      themselves - otherwise they would be rounded twice)
    out['app-icon.svg'] = svg((0, 0, 512, 512), '<rect id="bg" width="512" height="512" rx="112" fill="#060606"/>' + P(mark_d, SILVER), size=(512, 512))
    out['app-icon-square.svg'] = svg((0, 0, 512, 512), '<rect id="bg" width="512" height="512" fill="#060606"/>' + P(mark_d, SILVER), size=(512, 512))
    # ---- round avatars (Google, WhatsApp, Instagram ...): full-bleed square, the platform cuts the circle;
    #      mark at 86 % of the diameter (AVATAR). Same mark path, only the viewBox is tighter.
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
    LOGO_NAT = by_w(vb_logo, LOGO_MIN_W)                 # natural size = minimum size (D 40.1 px)
    out['logo-dark.svg'] = svg(vb_logo, P(mark_d, SILVER) + P(wm['jaga'], WHITE) + P(wm['glob'], SILVER), size=LOGO_NAT)
    out['logo-light.svg'] = svg(vb_logo, P(mark_d, BLACK) + P(wm['jaga'], BLACK) + P(wm['glob'], BLACK), size=LOGO_NAT)
    # ---- silver (screen only): ONE gradient, on GLOBAL only; the mark stays flat silver (no coin/medal effect)
    gb = wm['glob_b']
    out['logo-dark-silver.svg'] = svg(vb_logo, P(mark_d, SILVER) + P(wm['jaga'], WHITE) + P(wm['glob'], 'url(#sg)'),
                                      css_grad('sg', gb[0], gb[1], gb[2], gb[3]), size=LOGO_NAT)
    # ---- wordmark alone (same coordinates as in the lockup)
    ink_h = wm['ymax'] - wm['ymin']
    mw = 0.04 * ink_h
    vb_wm = (wm['xmin'] - mw, wm['ymin'] - mw, wm['xmax'] - wm['xmin'] + 2 * mw, ink_h + 2 * mw)
    out['wordmark-dark.svg'] = svg(vb_wm, P(wm['jaga'], WHITE) + P(wm['glob'], SILVER), size=by_w(vb_wm, WORDMARK_MIN_W))
    out['wordmark-light.svg'] = svg(vb_wm, P(wm['jaga'], BLACK) + P(wm['glob'], BLACK), size=by_w(vb_wm, WORDMARK_MIN_W))
    # ---- website navigation (mark 30 px): pixel-exact lockup in CSS px (1 unit = 1 px at the natural size).
    #      1x: the hinted 30 px cut at x/y 1..31; cap height 20 px on whole pixels (cap top 6, baseline 26, cap centre =
    #      mark centre 16), mark/cap 1.5, gap 16 px = 0.8 cap, JAGA ink starts at x 47. -2x: identical box and type, the
    #      master mark instead of the cut (for DPR >= 1.5 via srcset; the mark is then >= 45 device px).
    nav = nav_lockup(mark_d)
    out.update(nav['files'])
    # ---- stacked
    st = stacked(mark_d, p)
    out['stacked-dark.svg'] = st['make']('dark')
    out['stacked-light.svg'] = st['make']('light')
    meta = dict(opt_dy=opt_dy, size=size, cap=cap, gap=gap, base=base, vb_logo=vb_logo, wm=wm, mark_d=mark_d,
                mark_path=mark_path, stacked=st, fav_d=fav_d, nav=nav)
    return out, meta


NAV_BOX = dict(m=1, cap=20, gap=16)     # px: margin around the mark, cap height, mark -> J gap


def nav_mark_2x_d(mark_d):
    """the master mark path, placed at x/y 1..31 of the nav box (scale 30/320) - same outline, other coordinates"""
    k = NAV['R'] * 2 / (MK1 - MK0)
    off = NAV_BOX['m'] - MK0 * k
    return path_to_d(geom.to_path(mark_d), k, off, off)


def nav_lockup(mark_d):
    m, cap, gap = NAV_BOX['m'], NAV_BOX['cap'], NAV_BOX['gap']
    D = 2 * NAV['R']
    g, q = fav_cut(30)
    cut_d = path_to_d(geom.clean(g, 0.02, snap3), 1, m, m)
    size = cap / CAP
    base = m + D / 2 + cap / 2                             # cap centre on the mark centre (centroid offset < 0.02 px)
    wm = wordmark(size, m + D + gap, base)
    W = math.ceil(wm['xmax'] + m)
    vb = (0, 0, W, D + 2 * m)
    files = {}
    for suf, md in (('', cut_d), ('-2x', nav_mark_2x_d(mark_d))):
        files[f'logo-nav-dark{suf}.svg'] = svg(vb, P(md, SILVER) + P(wm['jaga'], WHITE) + P(wm['glob'], SILVER), size=(W, D + 2 * m))
        files[f'logo-nav-light{suf}.svg'] = svg(vb, P(md, BLACK) + P(wm['jaga'], BLACK) + P(wm['glob'], BLACK), size=(W, D + 2 * m))
    return dict(files=files, W=W, H=D + 2 * m, size=size, base=base, cap=cap, wm=wm,
                stem=STEMS[700] * size, ratio=3 / (STEMS[700] * size))


ST = dict(w_jaga=700, w_glob=800,   # 700 is the lead weight everywhere; only the small GLOBAL line is one step heavier
          # JAGA is set at the SAME size as in the horizontal lockup (mark = 1.52 x cap height): the same weight
          # relation mark : type (0.89) in both lockups, and the same JAGA outline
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
    # every line is centred OPTICALLY on the mark axis (optical_edges: the J's open upper left and the A's diagonal,
    # the L's arm ...), not by its ink box
    opt = {}
    def centred(word, font, size, base, kern=None):
        w0 = setword(word, font, size, t, 0, base, kern)
        oL, oR = optical_edges(w0['path'], base - size * CAP, base, size * CAP)
        dx = MC - (oL + oR) / 2
        w = setword(word, font, size, t, dx, base, kern)
        b = w['bounds']
        opt[word] = dict(ink_centre=(b[0] + b[2]) / 2 - MC, optical=(oL + oR) / 2 + dx - MC, shift=dx - (MC - (w0['bounds'][0] + w0['bounds'][2]) / 2))
        return w
    jj = centred('JAGA', fj, s1, y1)
    gg = centred('GLOBAL', fg, s2, y2, KERN_GLOBAL)
    bottom = y2; sub_d = None; sub_info = {}
    if ST['sub']:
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
        sub_info = dict(size=ssz, cap=sub['capHeight'], stem=None)
    xmin = min(jj['bounds'][0], gg['bounds'][0], MK0); xmax = max(jj['bounds'][2], gg['bounds'][2], MK1)
    if sub_d:
        sb = geom.to_path(sub_d).bounds; xmin = min(xmin, sb[0]); xmax = max(xmax, sb[2])
    Ht = bottom - MK0
    m = 0.04 * Ht
    # viewBox symmetric about the mark axis: whoever centres the SVG in a layout centres the logo correctly
    half = max(MC - xmin, xmax - MC) + m
    vb = (MC - half, MK0 - m, 2 * half, Ht + 2 * m)
    nat = by_w(vb, ST_MIN_W)                               # natural size = minimum size (README)

    def make(mode):
        if mode == 'dark':     # sub line in silver (12.8:1 on #060606) - it carries "webdesign" on signs and vehicles
            b = P(mark_d, SILVER) + P(jj['d'], WHITE) + P(gg['d'], SILVER) + (P(sub_d, SILVER) if sub_d else '')
        else:                  # everything #060606: survives stamp, fax, one-colour print
            b = P(mark_d, BLACK) + P(jj['d'], BLACK) + P(gg['d'], BLACK) + (P(sub_d, BLACK) if sub_d else '')
        return svg(vb, b, size=nat)
    return dict(make=make, s1=s1, s2=s2, cap1=cap1, cap2=cap2, ov=ov, vb=vb, sub=sub_info, opt=opt, nat=nat,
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
    nv = meta['nav']
    print('  nav: %dx%d px, mark 30 px (cut), cap %d px (font %.2f), baseline y %d, mark/cap %.2f | cut strokes 3 px / type stem %.2f px'
          ' -> %.2f | width at D = 30: master lockup would be %.1f px' % (
              nv['W'], nv['H'], nv['cap'], nv['size'], nv['base'], 30 / nv['cap'], nv['stem'], nv['ratio'],
              30 / 320 * meta['vb_logo'][2]))
    print('  stacked optical centring (ink centre - axis): JAGA %.1f, GLOBAL %.1f units | natural size %s' % (
        st['opt']['JAGA']['ink_centre'], st['opt']['GLOBAL']['ink_centre'], 'x'.join(f3(v) for v in st['nat'])))
    vb = meta['vb_logo']
    print('  minimum sizes (D = mark diameter, master >= %d px): mark.svg %d px -> D %.1f | logo %d px -> D %.1f | '
          'stacked %d px -> D %.1f, sub cap %.1f px' % (
              MASTER_MIN_D, MARK_MIN, MARK_MIN * 320 / 345.6, LOGO_MIN_W, LOGO_MIN_W * 320 / vb[2],
              ST_MIN_W, ST_MIN_W * 320 / st['vb'][2], ST_MIN_W * st['sub']['cap'] / st['vb'][2]))
    print('  wordmark %d px -> cap %.1f px | avatar-round %d px (mark %d %%) -> D %.1f' % (
        WORDMARK_MIN_W, WORDMARK_MIN_W * meta['cap'] / (meta['wm']['xmax'] - meta['wm']['xmin'] + 0.08 * (meta['wm']['ymax'] - meta['wm']['ymin'])),
        AVATAR_MIN, round(AVATAR * 100), AVATAR_MIN * AVATAR))
    ps = print_sizes()
    print('  print (smallest gap of each file >= %s mm): ' % ' / '.join('%.2f' % v for v in ps['gap_mm'].values()) +
          ' | '.join('%s %s mm' % (k, ' / '.join(str(v) for v in ps[k].values())) for k in ('logo', 'mark', 'stacked', 'wordmark')) +
          ' | mark: smallest gap %.4f D -> D >= %.2f mm' % (ps['gap_per_D'], ps['mark_D_mm']))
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
NAV_FILES = ['logo-nav-dark', 'logo-nav-light', 'logo-nav-dark-2x', 'logo-nav-light-2x']
ALL_FILES = LOGO_FILES + FAV_FILES + NAV_FILES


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


def pixel_edge_check(n, alpha, stride=None, ox=0, oy=0):
    """alpha = coverage 0..255 per pixel. Pixel cut rendered at n px, scale 1: in the region of the equator arms and the stem (every pixel within 1 px of an
    arm or of the stem, but not touching the ring or the J's bowl) every pixel must be fully on or fully off.
    stride/ox/oy: the cut sits at (ox, oy) inside a larger raster of width `stride` (the nav lockup)."""
    stride = stride or n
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
            a = alpha[(y + oy) * stride + x + ox]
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
        pixel = n.startswith('favicon') or re.match(r'mark-\d+', n) or re.match(r'logo-nav-(dark|light)\.svg', n)
        nav2 = n.startswith('logo-nav') and n.endswith('-2x.svg')
        has_mark = not n.startswith('wordmark') and not pixel and not nav2
        same = (ref in s) if has_mark else ((nav_mark_2x_d(ref) in s) if nav2 else True)
        dec = re.findall(r'\d\.\d{4,}', s)
        if dec: bad.append('>3 decimals')
        if r['warnings']: bad += [w for w in r['warnings'] if 'gradient' not in w or n != 'logo-dark-silver.svg']
        flag = not r['errors'] and r['stroke_attrs'] == 0 and r['transforms'] == 0 and not bad and same
        ok &= flag
        print('  %-24s %s errors=%d strokes=%d transforms=%d size=%s fills=%s %s%s' % (
            n, 'OK ' if flag else 'BAD', len(r['errors']), r['stroke_attrs'], r['transforms'],
            'x'.join(r.get('size', ['-'])), sorted(fills),
            'mark=identical' if has_mark and same else ('pixel cut' if pixel else ('mark=master x 30/320' if nav2 and same else '')),
            (' bad=' + str(bad)) if bad else ''))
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
            if r.get('nw'):                                   # nav lockup at its natural size: the 30 px cut at (1, 1)
                part = pixel_edge_check(30, r['alpha'], r['nw'], NAV_BOX['m'], NAV_BOX['m'])
                msg += ' | %dx%d px: %d half-covered px on the mark\'s straight edges (arms, stem)' % (r['nw'], r['nh'], part)
                good &= part == 0
            elif r.get('n'):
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
    if len(sys.argv) > 1 and sys.argv[1] == '--sizes':          # minimum sizes as JSON (for package_extra.sh)
        print(json.dumps(min_sizes())); sys.exit(0)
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
