#!/usr/bin/env python3
"""JAGA Global - final logo system (winning concept MERIDIAN, final drawing "J-Achse").

    python3 build.py            -> writes all masters into this folder, then runs the checks
    python3 build.py --quick    -> masters only

Needs: skia-pathops + fonttools, python3 with fonttools for ../werkzeuge/textpath.py, Inter Tight TTFs in
../werkzeuge/fonts (or $JAGA_FONTS),
node + playwright for the optional renders (work/).

Construction unit: the mark is drawn on a 64-unit grid (H = 64 = outer diameter of the ring) and placed into
ONE master coordinate system (the 512 app-icon space, 1 unit = 5 px, mark from 96 to 416). Every file uses the
identical mark path string; files differ only in viewBox, colour and the surrounding type.
Everything is fill-only: no strokes, no transforms, no text, no fonts. Boolean union via skia-pathops.
"""
import sys, os, re, json, math, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.environ.get('JAGA_TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'werkzeuge')
FONT_DIR = os.environ.get('JAGA_FONTS') or os.path.join(TOOLS, 'fonts')
sys.path.insert(0, HERE)
import pathops                                    # noqa: E402
import geom                                       # noqa: E402
from geom import circle_d, ellipse_d, rect_d, band_d, path_to_d, f3   # noqa: E402

FONT = os.path.join(FONT_DIR, 'InterTight-700.ttf')
FONT_MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'

# ------------------------------------------------------------------ colours (the only ones allowed)
BLACK, WHITE, SILVER, STEEL = '#060606', '#f2f4f7', '#c9ced6', '#6f7783'
# website silver gradient (100deg) - only for logo-dark-silver.svg
GRAD_STOPS = [(0, '#8d95a1'), (0.38, '#f0f2f6'), (0.62, '#c9ced6'), (1, '#7a828e')]

# ------------------------------------------------------------------ mark parameters (64-unit grid)
M = dict(
    ring=9.0,          # FRAME weight: ring at 3/9 o'clock  (= O-side of Inter Tight 700 in the primary lockup)
    hcorr=0.875,       # optical correction for horizontals (ring poles, equator) - same ratio as Inter Tight's O
    line=6.4,          # DRAWING weight: J-axis (= H/10 = 0.71 x frame)
    stem_x=36.5,       # x of the J stem (grid centre = 32; +4.5 puts the J's area centroid on the centre)
    stem_R=0,          # radius of a curved stem (meridian curvature); 0 = straight axis (as in the Earth symbol)
    bowl_r=8.8,        # centreline radius of the J-bowl
    bowl_gap=4.6,      # clearance bowl -> ring at 6 o'clock (opens quickly: two convex curves)
    term_heading=-90,  # direction of the J-terminal (deg on screen, -90 = straight up -> horizontal cut)
    eq_gap=5.4,        # knock-out clearance equator -> J stem (>= H/12)
    right_stub=True,   # equator also right of the J?
)
UNIT = 5.0             # master units per grid unit (64 * 5 = 320 = 62.5 % of the 512 app icon)
ORIGIN = 96.0          # grid (0,0) in master coordinates  -> mark centred in the 512 icon

# ------------------------------------------------------------------ the mark
def j_centreline(p):
    """J centreline (the axis of the globe).
    stem: straight vertical (stem_R = 0; final) or a circular arc of radius Rs with a vertical tangent at x = xs
          on the equator (meridian curvature - explored in iteration 2, rejected: it leans like an italic J),
          starting inside the ring material at the top;
    bowl: tangent circular arc of radius rb turning left (clockwise on screen) up to the terminal heading;
    the switch point is solved so that the bowl keeps 'bowl_gap' from the ring."""
    C = 32.0
    wp = p['ring'] * p['hcorr']; wm = p['line']
    xs, Rs, rb = p['stem_x'], p['stem_R'], p['bowl_r']
    target = 64 - wp - p['bowl_gap'] - wm * p['hcorr'] / 2   # lowest point of the bowl centreline
    y_top = wp * 0.45                                    # stem starts inside the ring material
    if Rs:
        Oc = (xs - Rs, C)                                # centre of the stem arc
        def stem_pt(y): return (Oc[0] + math.sqrt(Rs * Rs - (y - C) ** 2), y)
        def stem_dir(y):                                 # unit tangent, heading down
            x = stem_pt(y)[0] - Oc[0]; dy = y - C
            tx, ty = -dy, x; tl = math.hypot(tx, ty); return (tx / tl, ty / tl)
    else:
        def stem_pt(y): return (xs, y)
        def stem_dir(y): return (0.0, 1.0)
    def bowl(y1):
        P = stem_pt(y1); hx, hy = stem_dir(y1)
        O = (P[0] - hy * rb, P[1] + hx * rb)
        return O, P, (hx, hy)
    lo, hi = C, 64.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if bowl(mid)[0][1] + rb > target: hi = mid
        else: lo = mid
    y1 = lo
    O, P, (hx, hy) = bowl(y1)
    def stem(u):
        return stem_pt(y_top + (y1 - y_top) * u)
    a0 = math.atan2(P[1] - O[1], P[0] - O[0])
    h0 = math.degrees(math.atan2(hy, hx)); h1 = p['term_heading']
    while h1 <= h0: h1 += 360
    sweep = math.radians(h1 - h0)
    def arc(u):
        ang = a0 + sweep * u
        return (O[0] + rb * math.cos(ang), O[1] + rb * math.sin(ang))
    len_s = sum(math.dist(stem(i / 200), stem((i + 1) / 200)) for i in range(200))
    info = dict(y1=y1, O=O, rb=rb, x_eq=stem_pt(C)[0], top=stem(0), end=arc(1.0), sweep_deg=math.degrees(sweep),
                stem_pt=stem_pt, stem_dir=stem_dir)
    return geom.chain((stem, len_s), (arc, rb * sweep)), info

def mark_geometry(p=M):
    """returns (pathops.Path in grid units, info)"""
    C = 32.0
    ws = p['ring']; wp = ws * p['hcorr']; wm = p['line']; we = wm * p['hcorr']
    ring = geom.difference([circle_d(C, C, 32)], [ellipse_d(C, C, 32 - ws, 32 - wp)])
    cl, info = j_centreline(p)
    jband = geom.to_path(band_d(cl, wm, n=72, hcorr=p['hcorr']))
    x_in = ws * 0.5                                        # bars start inside the ring material
    xj = info['x_eq'] - wm / 2 - p['eq_gap']               # left bar ends before the J stem (knock-out)
    bars = [rect_d(x_in, C - we / 2, xj, C + we / 2)]
    if p['right_stub']:
        bars.append(rect_d(info['x_eq'] + wm / 2 + p['eq_gap'], C - we / 2, 64 - x_in, C + we / 2))
    acc = ring
    for q in [jband] + [geom.to_path(b) for b in bars]:
        acc = pathops.op(acc, q, pathops.PathOp.UNION, fix_winding=True)
    info.update(ws=ws, wp=wp, wm=wm, we=we, bar_end=xj)
    return acc, info

def master_mark_d(p=M):
    g, info = mark_geometry(p)
    return path_to_d(g, UNIT, ORIGIN, ORIGIN), info

# ------------------------------------------------------------------ type
def textpath(text, font, size, tracking, x=0.0, y=0.0):
    cmd = ['python3', '-I', TOOLS + '/textpath.py', '--text', text, '--font', font, '--size', repr(size),
           '--tracking', repr(tracking), '--kern', '--x', repr(x), '--y', repr(y)]
    j = json.loads(subprocess.check_output(cmd, text=True))
    pth = geom.to_path(j['d'])
    j['bounds'] = pth.bounds
    j['d'] = path_to_d(pth)                               # normalise + round to 3 decimals
    return j


# ------------------------------------------------------------------ lockup parameters
L = dict(
    tracking=0.28,        # em, "JAGA GLOBAL" (website nav: .30em; .28 balances the heavier mark)
    word_extra=0.04,      # em added to the word space (keeps JAGA | GLOBAL apart in the one-colour version)
    gap_caps=0.80,        # ink gap mark -> J, in cap heights (>= 1.6 x letter gap)
    optical_dy='centroid',# align the cap-height centre with the mark's area centroid (not the bbox centre)
)
CAP = 0.72754             # Inter Tight cap height / em
STEM = 0.1525             # Inter Tight 700 vertical stem / em (L 15.33, J 15.18 @100)
O_SIDE = 0.1558           # Inter Tight 700 'O' side thickness / em

def font_size_for_lockup(p=M):
    """size so that the ring's side weight equals the O-side of the wordmark (mark and type share one weight)"""
    return p['ring'] * UNIT / O_SIDE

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

def build_all(p=M):
    mark_d, info = master_mark_d(p)
    H = MK1 - MK0
    out = {}
    # ---- mark
    m = 0.04 * H
    vb_mark = (MK0 - m, MK0 - m, H + 2 * m, H + 2 * m)
    out['mark.svg'] = svg(vb_mark, P(mark_d, SILVER))
    out['mark-light.svg'] = svg(vb_mark, P(mark_d, BLACK))
    # ---- app icon (512)
    out['app-icon.svg'] = svg((0, 0, 512, 512), '<rect id="bg" width="512" height="512" rx="112" fill="#060606"/>' + P(mark_d, SILVER))
    # ---- horizontal lockup
    size = font_size_for_lockup(p)
    cap = size * CAP
    cx_, cy_, _ = geom.centroid(mark_geometry(p)[0])
    opt_dy = (cy_ - 32.0) if L['optical_dy'] == 'centroid' else L['optical_dy']
    base = MC + opt_dy * UNIT + cap / 2                  # cap-height centre on the mark's area centroid
    gap = L['gap_caps'] * cap
    wm = wordmark(size, MK1 + gap, base)
    x0 = MK0 - m; x1 = wm['xmax'] + m
    vb_logo = (x0, MK0 - m, x1 - x0, H + 2 * m)
    out['logo-dark.svg'] = svg(vb_logo, P(mark_d, SILVER) + P(wm['jaga'], WHITE) + P(wm['glob'], SILVER))
    out['logo-light.svg'] = svg(vb_logo, P(mark_d, BLACK) + P(wm['jaga'], BLACK) + P(wm['glob'], BLACK))
    # ---- silver (screen only): mark + GLOBAL in the website gradient, one gradient per shape (100deg like CSS)
    def css_grad(gid, bx0, by0, bx1, by1, deg=100):
        th = math.radians(deg); dx, dy = math.sin(th), -math.cos(th)
        w, h = bx1 - bx0, by1 - by0; half = (abs(w * dx) + abs(h * dy)) / 2
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        stops = ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in GRAD_STOPS)
        return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{f3(cx - dx * half)}" y1="{f3(cy - dy * half)}" '
                f'x2="{f3(cx + dx * half)}" y2="{f3(cy + dy * half)}">{stops}</linearGradient>')
    gb = wm['glob_b']
    defs = css_grad('sm', MK0, MK0, MK1, MK1) + css_grad('sg', gb[0], gb[1], gb[2], gb[3])
    out['logo-dark-silver.svg'] = svg(vb_logo, P(mark_d, 'url(#sm)') + P(wm['jaga'], WHITE) + P(wm['glob'], 'url(#sg)'), defs)
    # ---- wordmark alone (same coordinates as in the lockup)
    ink_h = wm['ymax'] - wm['ymin']
    mw = 0.04 * ink_h                                   # 4 % of the artwork height, as for all masters
    vb_wm = (wm['xmin'] - mw, wm['ymin'] - mw, wm['xmax'] - wm['xmin'] + 2 * mw, ink_h + 2 * mw)
    out['wordmark-dark.svg'] = svg(vb_wm, P(wm['jaga'], WHITE) + P(wm['glob'], SILVER))
    out['wordmark-light.svg'] = svg(vb_wm, P(wm['jaga'], BLACK) + P(wm['glob'], BLACK))
    # ---- stacked
    st = stacked(mark_d, p)
    out['stacked-dark.svg'] = st('dark')
    out['stacked-light.svg'] = st('light')
    meta = dict(info=info, opt_dy=opt_dy, size=size, cap=cap, gap=gap, base=base, vb_logo=vb_logo, wm=wm, mark_d=mark_d)
    return out, meta

ST = dict(mark_caps=2.5, gap_caps=0.62, line_gap_caps=0.42, sub=True, sub_tracking=0.16, sub_gap_caps=0.62, global_scale=None)

def stacked(mark_d, p):
    H = MK1 - MK0
    # JAGA on line 1 (size s1), GLOBAL on line 2 scaled to the same ink width
    cap1 = H / ST['mark_caps']
    s1 = cap1 / CAP
    t = L['tracking']
    j1 = textpath('JAGA', FONT, s1, t)
    wj = j1['bounds'][2] - j1['bounds'][0]
    g1 = textpath('GLOBAL', FONT, s1, t)
    wg = g1['bounds'][2] - g1['bounds'][0]
    s2 = s1 * wj / wg if ST['global_scale'] is None else s1 * ST['global_scale']
    for _ in range(3):                                     # tracking is in em -> iterate width match
        g2 = textpath('GLOBAL', FONT, s2, t)
        s2 *= wj / (g2['bounds'][2] - g2['bounds'][0])
    cap2 = s2 * CAP
    y1 = MK1 + ST['gap_caps'] * cap1 + cap1                     # baseline JAGA
    y2 = y1 + ST['line_gap_caps'] * cap1 + cap2                 # baseline GLOBAL
    jj = textpath('JAGA', FONT, s1, t, 0, y1); x_j = MC - (jj['bounds'][0] + jj['bounds'][2]) / 2
    jj = textpath('JAGA', FONT, s1, t, x_j, y1)
    gg = textpath('GLOBAL', FONT, s2, t, 0, y2); x_g = MC - (gg['bounds'][0] + gg['bounds'][2]) / 2
    gg = textpath('GLOBAL', FONT, s2, t, x_g, y2)
    bottom = y2; sub_d = None
    if ST['sub']:
        # sub line in JetBrains Mono, sized so that its ink width equals the JAGA/GLOBAL block (justified block)
        txt = 'WEBDESIGN · NORDHORN'
        wj_ink = jj['bounds'][2] - jj['bounds'][0]
        ssz = 20.0
        for _ in range(4):
            sb = textpath(txt, FONT_MONO, ssz, ST['sub_tracking'])['bounds']
            ssz *= wj_ink / (sb[2] - sb[0])
        sub = textpath(txt, FONT_MONO, ssz, ST['sub_tracking'])
        ys = y2 + ST['sub_gap_caps'] * cap1 + sub['capHeight']
        sub = textpath(txt, FONT_MONO, ssz, ST['sub_tracking'], 0, ys)
        xs = MC - (sub['bounds'][0] + sub['bounds'][2]) / 2
        sub = textpath(txt, FONT_MONO, ssz, ST['sub_tracking'], xs, ys)
        sub_d = sub['d']; bottom = ys
        ST['_sub_cap_ratio'] = sub['capHeight'] / cap1
    xmin = min(jj['bounds'][0], gg['bounds'][0], MK0); xmax = max(jj['bounds'][2], gg['bounds'][2], MK1)
    if sub_d:
        sb = geom.to_path(sub_d).bounds; xmin = min(xmin, sb[0]); xmax = max(xmax, sb[2])
    Ht = bottom - MK0
    m = 0.04 * Ht
    vb = (xmin - m, MK0 - m, xmax - xmin + 2 * m, Ht + 2 * m)
    def make(mode):
        if mode == 'dark':
            b = P(mark_d, SILVER) + P(jj['d'], WHITE) + P(gg['d'], SILVER) + (P(sub_d, STEEL) if sub_d else '')
        else:
            b = P(mark_d, BLACK) + P(jj['d'], BLACK) + P(gg['d'], BLACK) + (P(sub_d, STEEL) if sub_d else '')
        return svg(vb, b)
    return make

def write_all(out):
    for name, content in out.items():
        with open(os.path.join(HERE, name), 'w', encoding='utf-8') as fh:
            fh.write(content)
    print('wrote', ', '.join(sorted(out)))

def report(meta, p=M):
    """designed clearances in grid units (H = 64) - all must be >= H/16 = 4"""
    i = meta['info']; C = 32.0
    wp = p['ring'] * p['hcorr']; we = p['line'] * p['hcorr']
    term_top = i['end'][1]
    rows = {
        'ring side / pole': (p['ring'], wp),
        'J stem / J bowl bottom (stress)': (p['line'], p['line'] * p['hcorr']),
        'equator': (we,),
        'knock-out equator <-> J (both sides)': (p['eq_gap'],),
        'terminal top <-> equator': (term_top - (C + we / 2),),
        'bowl <-> ring (6 o clock)': (p['bowl_gap'],),
        'terminal <-> ring (left)': (i['end'][0] - p['line'] / 2 - (C - (32 - p['ring']) * math.sqrt(max(0, 1 - ((term_top - C) / (32 - wp)) ** 2))),),
        'J bowl counter width': (2 * (p['bowl_r'] - p['line'] / 2),),
        'right equator stub length': (64 - p['ring'] - (i['x_eq'] + p['line'] / 2 + p['eq_gap']),),
    }
    for k, v in rows.items():
        print('  %-40s %s' % (k, ' / '.join('%.2f (H/%.1f)' % (x, 64 / x) for x in v)))
    cx, cy, area = geom.centroid(mark_geometry(p)[0])
    print('  mark centroid %.2f / %.2f (centre 32/32) -> lockup baseline shifted %.2f grid units' % (cx, cy, meta['opt_dy']))
    print('  lockup: font %.1f, cap %.1f, mark/cap %.3f, gap/cap %.2f, ring = O-side %.1f' % (
        meta['size'], meta['cap'], 320 / meta['cap'], meta['gap'] / meta['cap'], O_SIDE * meta['size']))

def checks():
    """same mark path in every file, svgcheck clean, fill-only, colour whitelist"""
    import glob
    ok = True
    allowed = {BLACK, WHITE, SILVER, STEEL}
    names = ['logo-dark', 'logo-light', 'logo-dark-silver', 'stacked-dark', 'stacked-light', 'mark', 'mark-light',
             'wordmark-dark', 'wordmark-light', 'app-icon']
    files = [os.path.join(HERE, n + '.svg') for n in names]
    ref = re.findall(r'<path[^>]*d="([^"]+)"', open(os.path.join(HERE, 'mark.svg')).read())[0]
    res = subprocess.run(['python3', '-I', TOOLS + '/svgcheck.py'] + files, capture_output=True, text=True)
    for line in res.stdout.splitlines():
        r = json.loads(line); n = os.path.basename(r['file'])
        s = open(r['file']).read()
        fills = set(r['fills'])
        grad = set(re.findall(r'stop-color="([^"]+)"', s))
        bad = [f for f in fills if f not in allowed and not f.startswith('url(')]
        if n != 'logo-dark-silver.svg' and (grad or any(f.startswith('url(') for f in fills)): bad.append('gradient')
        has_mark = not n.startswith('wordmark')
        same = (ref in s) if has_mark else True
        flag = not r['errors'] and r['stroke_attrs'] == 0 and r['transforms'] == 0 and not bad and same
        ok &= flag
        print('  %-22s %s errors=%d strokes=%d transforms=%d fills=%s %s%s' % (n, 'OK ' if flag else 'BAD', len(r['errors']),
              r['stroke_attrs'], r['transforms'], sorted(fills), 'mark=identical' if has_mark and same else '',
              (' bad=' + str(bad)) if bad else ''))
    print('checks:', 'all OK' if ok else 'FAILED')
    return ok

if __name__ == '__main__':
    out, meta = build_all()
    write_all(out)
    report(meta)
    if '--quick' not in sys.argv:
        sys.exit(0 if checks() else 1)
