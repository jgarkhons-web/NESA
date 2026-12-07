#!/usr/bin/env python3
"""JAGA Global - final logo system, round 2 ("J-Achse", curved equator).

    python3 build.py            -> writes all masters into this folder, then measures + checks
    python3 build.py --quick    -> masters + measurement only

Needs: skia-pathops + fonttools (scratchpad venv), system python3 with fonttools for tools/textpath.py.

Construction unit: the mark is drawn on a 64-unit grid (H = 64 = outer diameter of the ring) and placed into ONE
master coordinate system (the 512 app-icon space, 1 unit = 5, mark from 96 to 416). Every logo file uses the
identical mark path string; files differ only in viewBox, colour and the surrounding type.
The mark is built from real primitives (jmark.py): circle/ellipse quarters, straight lines, one cubic per bowl
quarter - no sampled curves. Fill-only, no strokes, no transforms, no text. Boolean union via skia-pathops.
The favicon cuts (16/32 px) are separate, pixel-hinted drawings of the same construction.
"""
import sys, os, re, json, math, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.environ.get('JAGA_TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'werkzeuge')
FONT_DIR = os.environ.get('JAGA_FONTS') or os.path.join(TOOLS, 'fonts')
sys.path.insert(0, HERE)
import geom                                       # noqa: E402
import jmark                                      # noqa: E402
from geom import path_to_d, f3                    # noqa: E402

FONTS = {w: os.path.join(FONT_DIR, f'InterTight-{w}.ttf') for w in (600, 700, 800)}
FONT = FONTS[700]
FONT_MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'

# ------------------------------------------------------------------ colours (the only ones allowed)
BLACK, WHITE, SILVER, STEEL = '#060606', '#f2f4f7', '#c9ced6', '#6f7783'
# silver gradient for GLOBAL in logo-dark-silver.svg only: starts AT silver (no dark jump after JAGA's white A),
# one highlight, ends no darker than #8d95a1 (website gradient colours, re-weighted)
GRAD_STOPS = [(0, '#c9ced6'), (0.38, '#f0f2f6'), (0.62, '#c9ced6'), (1, '#8d95a1')]

# ------------------------------------------------------------------ mark parameters (64-unit grid, y down)
HC = 0.875                     # optical correction for horizontals (ring poles, equator, bowl bottom) = Inter Tight's O
M = dict(
    cx=32, cy=32, R=32,
    ring=8.5, pole=8.5 * HC,   # FRAME: ring side 8.5, poles 7.4375
    line=7.2, wb=7.2 * HC,     # DRAWING: J stem/hook 7.2 (= 0.82 x J-stem of the wordmark), bowl bottom 6.3
    stem_r=40.6,               # right edge of the stem (stem 33.4 .. 40.6)
    stem_top=3.0,              # the stem starts inside the ring material (T-joint with the pole)
    bowl_w=22.0,               # outer width of the J bowl (hook outer edge at 18.6)
    bowl_y=39.8,               # height where the bowl curves start (hook side); the stem side starts `lead` higher
    lead=1.0,                  # curvature onset 1 unit above the hook side -> soft stem->bowl transition
    bowl_bottom=50.8,          # outer bottom of the bowl
    k_out=0.615, k_in=0.645,   # handle ratios (circle = 0.552): superelliptic bowl, measured on Inter Tight's J
    term_y=39.8,               # terminal: horizontal cut at this height
    eq_cx=32, eq_cy=27.2, eq_rx=26.5, eq_ry=4.5,   # equator = lower half of this ellipse (a latitude seen from above)
    eq_t=7.2 * HC,             # equator thickness 6.3 (vertical)
    eq_gap=5.0,                # knock-out: equator stops 5 units before the stem, both sides
    right_stub=True,
)
MIN_GAP = 64 / 16              # briefing rule 4: every line AND every gap >= H/16 = 4 grid units (= 20 master units)
UNIT = 5.0                     # master units per grid unit (64 * 5 = 320 = 62.5 % of the 512 app icon)
ORIGIN = 96.0                  # grid (0,0) in master coordinates -> mark centred in the 512 icon

# ------------------------------------------------------------------ favicon cuts (pixel units, hinted)
FAV16 = dict(R=7, ring=2, pole=1.5, stem=9, hook=5, term=9, bottom=11, eq=7, gap=1, right_stub=True, chamfer_hook=1)
FAV32 = dict(cx=16, cy=16, R=14, ring=4, pole=3, line=3, wb=3, stem_r=20, stem_top=3, bowl_w=10, bowl_y=19.5, lead=0.5,
             bowl_bottom=24, k_out=0.615, k_in=0.645, term_y=19, eq_cx=16, eq_cy=13.5, eq_rx=11.6, eq_ry=2, eq_t=3,
             eq_gap=2, right_stub=True)


def snap3(pt):
    return (round(pt[0], 3), round(pt[1], 3))


def mark_geometry(p=M):
    """returns (pathops.Path in grid units, parts)"""
    return jmark.union(p, min_len=0.1)


def master_mark_d(p=M):
    g, q = mark_geometry(p)
    # place into master space and round there (so that straight edges come out as exact H/V commands)
    import pathops
    t = pathops.Path(); pen = t.getPen()
    from fontTools.pens.transformPen import TransformPen
    g.draw(TransformPen(pen, (UNIT, 0, 0, UNIT, ORIGIN, ORIGIN)))
    t = geom.clean(t, min_len=0.5, snap=snap3)       # no segment shorter than 0.5 master units
    return path_to_d(t), t, q


def measure(p=M, verbose=True):
    """measured clearances of the master (grid units). Aborts the build if any is below H/16."""
    r, q = jmark.clearances(p)
    ok = True
    rows = []
    for k, (v, a, b) in r.items():
        bad = v < MIN_GAP - 1e-6
        ok &= not bad
        where = '' if a is None else ' at (%.1f,%.1f)-(%.1f,%.1f) master (%.0f,%.0f)' % (
            a[0], a[1], b[0], b[1], ORIGIN + UNIT * a[0], ORIGIN + UNIT * a[1])
        rows.append((k, v, bad, where))
    for k, v in jmark.widths(p).items():
        bad = v < MIN_GAP - 1e-6
        ok &= not bad
        rows.append((k + ' (width)', v, bad, ''))
    if verbose:
        print('measured clearances / widths (grid units, H = 64, minimum H/16 = 4):')
        for k, v, bad, where in rows:
            print('  %-46s %6.2f = H/%-5.1f %5.1f master %s%s' % (k, v, 64 / v, v * UNIT, 'BELOW H/16!' if bad else 'ok', where))
    return ok, rows


def measure_fav(verbose=True):
    """pixel cuts: axis-aligned gaps are whole pixels by construction; report the true (diagonal) minimum too"""
    out = {}
    q16 = jmark.pixel16_parts(FAV16)
    r16 = jmark.clearances_of(q16, FAV16['stem'], FAV16['stem'] + 1, FAV16['bottom'], 7 / 32)
    q32 = jmark.parts(FAV32); ji = q32['ji']
    r32 = jmark.clearances_of(q32, ji['sl'], ji['sr'], ji['boti'], 14 / 32)
    for name, r, lim in (('favicon-16', r16, 0.75), ('favicon-32', r32, 1.75)):
        mn = min(v[0] for v in r.values())
        out[name] = (mn, mn >= lim)
        if verbose:
            print('  %s: ' % name + ', '.join('%s %.2f px' % (k, v[0]) for k, v in r.items()) + '  -> min %.2f px %s' % (mn, 'ok' if mn >= lim else 'TOO SMALL'))
    return all(v[1] for v in out.values())


# ------------------------------------------------------------------ type
def textpath(text, font, size, tracking, x=0.0, y=0.0):
    cmd = ['python3', '-I', TOOLS + '/textpath.py', '--text', text, '--font', font, '--size', repr(size),
           '--tracking', repr(tracking), '--kern', '--x', repr(x), '--y', repr(y)]
    j = json.loads(subprocess.check_output(cmd, text=True))
    pth = geom.to_path(j['d'])
    j['bounds'] = pth.bounds
    j['d'] = path_to_d(pth)                               # normalise + round to 3 decimals
    return j


L = dict(
    size=288.8,           # font size of the horizontal lockup - FIXED (decoupled from the ring weight):
                          #   cap 210.1, mark/cap 1.52, J-stem of the type 43.9, O-side 45
    tracking=0.28,        # em, "JAGA GLOBAL" (website nav: .30em; .28 balances the heavier mark)
    word_extra=0.04,      # em added to the word space (keeps JAGA | GLOBAL apart in the one-colour version)
    gap_caps=0.80,        # ink gap mark -> J, in cap heights (>= 1.6 x letter gap)
)
CAP = 0.72754             # Inter Tight cap height / em (1490/2048, all weights)
STEMS = {600: 267 / 2048, 700: 311 / 2048, 800: 355 / 2048}   # vertical stem of the J per em


def wordmark(size, x, base, t=None, extra=None):
    t = L['tracking'] if t is None else t
    extra = L['word_extra'] if extra is None else extra
    full = textpath('JAGA GLOBAL', FONT, size, t)
    gx_rel = full['glyphs'][5]['x'] + extra * size
    lsb = textpath('J', FONT, size, 0)['bounds'][0]       # ink offset of the J
    jaga = textpath('JAGA', FONT, size, t, x - lsb, base)
    glob = textpath('GLOBAL', FONT, size, t, x - lsb + gx_rel, base)
    xmin = jaga['bounds'][0]; xmax = glob['bounds'][2]
    return dict(jaga=jaga['d'], glob=glob['d'], xmin=xmin, xmax=xmax, cap=size * CAP,
                ymin=min(jaga['bounds'][1], glob['bounds'][1]), ymax=max(jaga['bounds'][3], glob['bounds'][3]),
                jaga_b=jaga['bounds'], glob_b=glob['bounds'])


def svg(vb, body, defs=''):
    x, y, w, h = vb
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f3(x)} {f3(y)} {f3(w)} {f3(h)}">'
            + (f'<defs>{defs}</defs>' if defs else '') + body + '</svg>\n')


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


def build_all(p=M):
    mark_d, mark_path, q = master_mark_d(p)
    H = MK1 - MK0
    out = {}
    # ---- mark
    m = 0.04 * H
    vb_mark = (MK0 - m, MK0 - m, H + 2 * m, H + 2 * m)
    out['mark.svg'] = svg(vb_mark, P(mark_d, SILVER))
    out['mark-light.svg'] = svg(vb_mark, P(mark_d, BLACK))
    # ---- app icons (512): with built-in corner radius (avatars, tiles, >= 48 px) and full-bleed square (iOS/Android
    #      round the corners themselves - otherwise they would be rounded twice)
    out['app-icon.svg'] = svg((0, 0, 512, 512), '<rect id="bg" width="512" height="512" rx="112" fill="#060606"/>' + P(mark_d, SILVER))
    out['app-icon-square.svg'] = svg((0, 0, 512, 512), '<rect id="bg" width="512" height="512" fill="#060606"/>' + P(mark_d, SILVER))
    # ---- favicon cuts (pixel-hinted, mark = 14/16 = 28/32 = 87.5 % of the tile)
    g16, _ = jmark.pixel16(FAV16)
    d16 = path_to_d(geom.clean(g16, 0.02, snap3))
    out['favicon-16.svg'] = svg((0, 0, 16, 16), '<rect id="bg" width="16" height="16" rx="3" fill="#060606"/>' + P(d16, SILVER))
    g32, _ = jmark.union(FAV32, min_len=0.02)
    d32 = path_to_d(geom.clean(g32, 0.02, snap3))
    fav32 = svg((0, 0, 32, 32), '<rect id="bg" width="32" height="32" rx="6" fill="#060606"/>' + P(d32, SILVER))
    out['favicon-32.svg'] = fav32
    out['favicon.svg'] = fav32                         # vector favicon = the 32 px drawing (see README)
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
    out['logo-dark.svg'] = svg(vb_logo, P(mark_d, SILVER) + P(wm['jaga'], WHITE) + P(wm['glob'], SILVER))
    out['logo-light.svg'] = svg(vb_logo, P(mark_d, BLACK) + P(wm['jaga'], BLACK) + P(wm['glob'], BLACK))
    # ---- silver (screen only): ONE gradient, on GLOBAL only; the mark stays flat silver (no coin/medal effect)
    gb = wm['glob_b']
    out['logo-dark-silver.svg'] = svg(vb_logo, P(mark_d, SILVER) + P(wm['jaga'], WHITE) + P(wm['glob'], 'url(#sg)'),
                                      css_grad('sg', gb[0], gb[1], gb[2], gb[3]))
    # ---- wordmark alone (same coordinates as in the lockup)
    ink_h = wm['ymax'] - wm['ymin']
    mw = 0.04 * ink_h
    vb_wm = (wm['xmin'] - mw, wm['ymin'] - mw, wm['xmax'] - wm['xmin'] + 2 * mw, ink_h + 2 * mw)
    out['wordmark-dark.svg'] = svg(vb_wm, P(wm['jaga'], WHITE) + P(wm['glob'], SILVER))
    out['wordmark-light.svg'] = svg(vb_wm, P(wm['jaga'], BLACK) + P(wm['glob'], BLACK))
    # ---- stacked
    st = stacked(mark_d, p)
    out['stacked-dark.svg'] = st['make']('dark')
    out['stacked-light.svg'] = st['make']('light')
    meta = dict(opt_dy=opt_dy, size=size, cap=cap, gap=gap, base=base, vb_logo=vb_logo, wm=wm, mark_d=mark_d,
                mark_path=mark_path, stacked=st, d16=d16, d32=d32)
    return out, meta


ST = dict(mark_caps=2.2,        # mark = 2.2 x cap height of JAGA
          w_jaga=600, w_glob=800,   # two weights: GLOBAL (smaller) one step heavier -> both lines carry similar stems
          gap_caps=0.62, line_gap_caps=0.42, sub=True, sub_tracking=0.16, sub_gap_caps=0.62,
          overhang_caps=0.13)   # the J's hook hangs out to the left (optical alignment of the left edge)


def stacked(mark_d, p):
    H = MK1 - MK0
    cap1 = H / ST['mark_caps']
    s1 = cap1 / CAP
    t = L['tracking']
    fj, fg = FONTS[ST['w_jaga']], FONTS[ST['w_glob']]
    ov = ST['overhang_caps'] * cap1
    j1 = textpath('JAGA', fj, s1, t)
    wj = j1['bounds'][2] - j1['bounds'][0]
    target = wj - ov                                       # GLOBAL = JAGA minus the J-hook overhang
    s2 = s1 * 0.66
    for _ in range(5):                                     # tracking is in em -> iterate width match
        g2 = textpath('GLOBAL', fg, s2, t)
        s2 *= target / (g2['bounds'][2] - g2['bounds'][0])
    cap2 = s2 * CAP
    y1 = MK1 + ST['gap_caps'] * cap1 + cap1                # baseline JAGA
    y2 = y1 + ST['line_gap_caps'] * cap1 + cap2            # baseline GLOBAL
    gg = textpath('GLOBAL', fg, s2, t, 0, y2); x_g = MC - (gg['bounds'][0] + gg['bounds'][2]) / 2
    gg = textpath('GLOBAL', fg, s2, t, x_g, y2)
    # JAGA: right edge flush with GLOBAL (A foot / L arm), left edge = J hook overhangs by `ov`
    jj = textpath('JAGA', fj, s1, t, 0, y1); x_j = gg['bounds'][2] - jj['bounds'][2]
    jj = textpath('JAGA', fj, s1, t, x_j, y1)
    bottom = y2; sub_d = None; sub_info = {}
    if ST['sub']:
        # sub line in JetBrains Mono, justified to the optical block width (= GLOBAL ink width), centred on the mark
        txt = 'WEBDESIGN · NORDHORN'
        w_blk = gg['bounds'][2] - gg['bounds'][0]
        ssz = 20.0
        for _ in range(5):
            sb = textpath(txt, FONT_MONO, ssz, ST['sub_tracking'])['bounds']
            ssz *= w_blk / (sb[2] - sb[0])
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
        if mode == 'dark':     # sub line in silver (12.6:1 on #060606) - it carries "webdesign" on signs and vehicles
            b = P(mark_d, SILVER) + P(jj['d'], WHITE) + P(gg['d'], SILVER) + (P(sub_d, SILVER) if sub_d else '')
        else:                  # everything #060606: survives stamp, fax, one-colour print
            b = P(mark_d, BLACK) + P(jj['d'], BLACK) + P(gg['d'], BLACK) + (P(sub_d, BLACK) if sub_d else '')
        return svg(vb, b)
    return dict(make=make, s1=s1, s2=s2, cap1=cap1, cap2=cap2, ov=ov, vb=vb, sub=sub_info,
                stem_jaga=STEMS[ST['w_jaga']] * s1, stem_glob=STEMS[ST['w_glob']] * s2,
                jaga_b=jj['bounds'], glob_b=gg['bounds'])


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
    print('  lockup: font %.1f, cap %.1f, mark/cap %.3f, gap/cap %.2f | ring side %.1f vs O-side %.1f | mark-J %.1f vs type-J %.1f'
          ' | equator %.1f vs G/A bars ~33-35' % (s, meta['cap'], 320 / meta['cap'], meta['gap'] / meta['cap'],
                                                  p['ring'] * UNIT, 0.1558 * s, p['line'] * UNIT, STEMS[700] * s, p['eq_t'] * UNIT))
    st = meta['stacked']
    print('  stacked: JAGA %d @ %.1f (cap %.1f, stem %.1f) | GLOBAL %d @ %.1f (cap %.1f, stem %.1f) -> stem ratio %.2f,'
          ' size ratio %.3f | overhang %.1f | ring/JAGA-stem %.2f, mark-J/JAGA-stem %.2f | sub %.1f (cap %.1f)' % (
              ST['w_jaga'], st['s1'], st['cap1'], st['stem_jaga'], ST['w_glob'], st['s2'], st['cap2'], st['stem_glob'],
              st['stem_glob'] / st['stem_jaga'], st['s2'] / st['s1'], st['ov'], p['ring'] * UNIT / st['stem_jaga'],
              p['line'] * UNIT / st['stem_jaga'], st['sub'].get('size', 0), st['sub'].get('cap', 0)))


LOGO_FILES = ['logo-dark', 'logo-light', 'logo-dark-silver', 'stacked-dark', 'stacked-light', 'mark', 'mark-light',
              'wordmark-dark', 'wordmark-light', 'app-icon', 'app-icon-square']
FAV_FILES = ['favicon', 'favicon-16', 'favicon-32']


def checks():
    """same mark path in every logo file, svgcheck clean, fill-only, colour whitelist, no tiny segments"""
    ok = True
    allowed = {BLACK, WHITE, SILVER, STEEL}
    files = [os.path.join(HERE, n + '.svg') for n in LOGO_FILES + FAV_FILES]
    ref = re.findall(r'<path[^>]*d="([^"]+)"', open(os.path.join(HERE, 'mark.svg')).read())[0]
    res = subprocess.run(['python3', '-I', TOOLS + '/svgcheck.py'] + files, capture_output=True, text=True)
    for line in res.stdout.splitlines():
        r = json.loads(line); n = os.path.basename(r['file'])
        s = open(r['file']).read()
        fills = set(r['fills'])
        grad = set(re.findall(r'stop-color="([^"]+)"', s))
        bad = [f for f in fills if f not in allowed and not f.startswith('url(')]
        if n != 'logo-dark-silver.svg' and (grad or any(f.startswith('url(') for f in fills)): bad.append('gradient')
        has_mark = not n.startswith('wordmark') and not n.startswith('favicon')
        same = (ref in s) if has_mark else True
        dec = re.findall(r'\d\.\d{4,}', s)
        if dec: bad.append('>3 decimals')
        flag = not r['errors'] and r['stroke_attrs'] == 0 and r['transforms'] == 0 and not bad and same
        ok &= flag
        print('  %-24s %s errors=%d strokes=%d transforms=%d fills=%s %s%s' % (n, 'OK ' if flag else 'BAD', len(r['errors']),
              r['stroke_attrs'], r['transforms'], sorted(fills),
              'mark=identical' if has_mark and same else ('pixel cut' if n.startswith('favicon') else ''),
              (' bad=' + str(bad)) if bad else ''))
    # segment hygiene of the master path
    t = geom.to_path(ref)
    short = [(v, pts) for segs in geom.segments(t) for v, pts in segs
             if (math.dist(pts[0], pts[-1]) if v == 'lineTo' else sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))) < 0.5]
    print('  master path segments < 0.5 units: %d' % len(short))
    ok &= not short
    print('checks:', 'all OK' if ok else 'FAILED')
    return ok


if __name__ == '__main__':
    gap_ok, _ = measure()
    fav_ok = measure_fav()
    if not (gap_ok and fav_ok):
        sys.exit('ABORT: a clearance is below the minimum (briefing rule 4) - nothing written')
    out, meta = build_all()
    write_all(out)
    report(meta)
    if '--quick' not in sys.argv:
        sys.exit(0 if checks() else 1)
