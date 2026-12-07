"""JAGA Global mark, round 2: built from real primitives (circle/ellipse quarters, straight lines, a few cubics).
All coordinates absolute; the same builder makes the 64-grid master and the pixel-hinted favicon cuts."""
import math
import geom
from geom import Contours, ellipse_path, rect_path, op

def j_path(p):
    """J = straight stem + superelliptic bowl (one cubic per quarter) + horizontally cut terminal.
    The bowl bottom is thinner (p['wb']) than the verticals (p['line']) -> stress like Inter Tight's J."""
    w = p['line']; wb = p['wb']
    sr = p['stem_r']; sl = sr - w
    hl = sr - p['bowl_w']; hr = hl + p.get('hook_w', w)          # hook (terminal) outer/inner x
    xc = (hl + sr) / 2
    yb = p['bowl_y']; bot = p['bowl_bottom']; boti = bot - wb
    lead = p.get('lead', 0.0)                                      # stem-side curves start a little higher
    rxo, ryo = sr - xc, bot - yb
    rxi, ryi = sl - xc, boti - yb
    ko, ki = p['k_out'], p['k_in']
    ty = p['term_y']
    c = Contours()
    c.M(sl, p['stem_top']).L(sr, p['stem_top']).L(sr, yb - lead)
    c.C(sr, yb - lead + ko * (ryo + lead), xc + ko * rxo, bot, xc, bot)          # outer, stem side
    c.C(xc - ko * rxo, bot, hl, yb + ko * ryo, hl, yb)                           # outer, hook side
    c.L(hl, ty).L(hr, ty).L(hr, yb)                                              # terminal: horizontal cut
    c.C(hr, yb + ki * ryi, xc - ki * (xc - hr), boti, xc, boti)                  # inner, hook side
    c.C(xc + ki * rxi, boti, sl, yb - lead + ki * (ryi + lead), sl, yb - lead)   # inner, stem side
    c.L(sl, p['stem_top'])
    return c.Z().p, dict(sl=sl, sr=sr, hl=hl, hr=hr, xc=xc, bot=bot, boti=boti, rxi=rxi, ryi=ryi)

def equator_band(p):
    """equator: lower half of an ellipse (a latitude seen slightly from above), band = the same arc shifted
    by +/- t/2 vertically (exact vertical thickness t, no offset-curve approximation). ry = 0 -> straight bar."""
    cx, cy, rx, ry, t = p['eq_cx'], p['eq_cy'], p['eq_rx'], p['eq_ry'], p['eq_t']
    if ry <= 0:
        return rect_path(cx - rx, cy - t / 2, cx + rx, cy + t / 2)
    k = geom.KAPPA; y0 = cy - t / 2; y1 = cy + t / 2
    c = Contours()
    c.M(cx - rx, y0)
    c.C(cx - rx, y0 + k * ry, cx - k * rx, y0 + ry, cx, y0 + ry)
    c.C(cx + k * rx, y0 + ry, cx + rx, y0 + k * ry, cx + rx, y0)
    c.L(cx + rx, y1)
    c.C(cx + rx, y1 + k * ry, cx + k * rx, y1 + ry, cx, y1 + ry)
    c.C(cx - k * rx, y1 + ry, cx - rx, y1 + k * ry, cx - rx, y1)
    return c.Z().p

def eq_centre_y(p, x):
    if p['eq_ry'] <= 0: return p['eq_cy']
    u = (x - p['eq_cx']) / p['eq_rx']
    return p['eq_cy'] + p['eq_ry'] * math.sqrt(max(0.0, 1 - u * u))

def parts(p):
    cx, cy, R = p['cx'], p['cy'], p['R']
    outer = ellipse_path(cx, cy, R, R)
    inner = ellipse_path(cx, cy, R - p['ring'], R - p['pole'])
    ring = op(outer, inner, 'DIFFERENCE')
    j, ji = j_path(p)
    band = op(equator_band(p), outer, 'INTERSECTION')     # the latitude never leaves the sphere's outline
    big = 4 * R
    eqL = op(band, rect_path(cx - big, cy - big, ji['sl'] - p['eq_gap'], cy + big), 'INTERSECTION')
    out = dict(ring=ring, inner=inner, j=j, eqL=eqL, ji=ji)
    if p.get('right_stub', True):
        out['eqR'] = op(band, rect_path(ji['sr'] + p['eq_gap'], cy - big, cx + big, cy + big), 'INTERSECTION')
    return out

def union(p, min_len=0.1, snap=None):
    q = parts(p)
    acc = q['ring']
    for k in ('j', 'eqL', 'eqR'):
        if k in q: acc = op(acc, q[k], 'UNION')
    return geom.clean(acc, min_len=min_len, snap=snap), q

def clearances_of(q, sl, sr, boti, unit=1.0):
    """every gap of a mark, measured on the real outlines (flattened, step 0.02 units)."""
    s = 0.02 * unit
    J = geom.flatten(q['j'], s)[0]
    ring_in = geom.flatten(q['inner'], s)[0]
    eqL = sum(geom.flatten(q['eqL'], s), [])
    eqR = sum(geom.flatten(q['eqR'], s), []) if 'eqR' in q else []
    y_eq_lo = max(y for _, y in eqL)
    tol = 1e-3 * unit
    j_low = [pt for pt in J if pt[1] > y_eq_lo + 0.5 * unit]              # J below the equator (bowl + hook)
    j_free = [pt for pt in J if pt[0] < sl - tol or pt[1] > boti - tol]    # bowl + hook without the stem
    stem_l = [pt for pt in J if abs(pt[0] - sl) < tol]
    r = {}
    r['bowl/hook <-> ring'] = geom.min_dist(j_low, ring_in)
    r['terminal/hook <-> equator'] = geom.min_dist(j_free, eqL)
    r['stem <-> equator left (knock-out)'] = geom.min_dist(stem_l, eqL)
    if eqR:
        r['J <-> equator right (knock-out)'] = geom.min_dist(J, eqR)
    return r

def clearances(p):
    q = parts(p); ji = q['ji']
    r = clearances_of(q, ji['sl'], ji['sr'], ji['boti'], p['R'] / 32)
    r['bowl counter width'] = (2 * ji['rxi'], None, None)
    r['bowl counter depth (terminal -> inner bottom)'] = (ji['boti'] - p['term_y'], None, None)
    return r, q

def widths(p):
    return {'ring side': p['ring'], 'ring pole': p['pole'], 'J stem / hook': p['line'], 'J bowl bottom': p['wb'],
            'equator': p['eq_t']}


# ---------------------------------------------------------------- 16 px cut: pixel-hinted polygons (1 px strokes, 45 deg corner chamfers)
def pixel16_parts(s):
    """s: stem (left column), hook (left column), term (terminal top row), eq (equator row), bottom (row of the bowl
    bottom), ring/pole widths, R; everything on integer pixel edges; the two outer J corners are chamfered (half pixels
    read as round at 16 px)."""
    from geom import Contours
    cx = cy = 8.0; R = s['R']
    outer = ellipse_path(cx, cy, R, R)
    inner = ellipse_path(cx, cy, R - s['ring'], R - s['pole'])
    ring = op(outer, inner, 'DIFFERENCE')
    st, hk, tm, bt = s['stem'], s['hook'], s['term'], s['bottom']
    top = cy - R + s['pole'] / 2
    c = Contours()
    ch = s.get('chamfer_hook', 1)
    c.M(st, top).L(st + 1, top).L(st + 1, bt).L(st, bt + 1).L(hk + ch, bt + 1).L(hk, bt + 1 - ch).L(hk, tm).L(hk + 1, tm)
    c.L(hk + 1, bt).L(st, bt)
    j = c.Z().p
    e = s['eq']; lift = s.get('eq_lift', 0.0)
    x_in = cx - R + s['ring'] / 2
    eqL = rect_path(x_in, e, st - s['gap'], e + 1)
    if lift:      # the last two pixels at the ring sit half a pixel higher: a hint of the curved equator
        eqL = op(op(eqL, rect_path(x_in, e - 1, cx - R + s['ring'] + 2, e + 2), 'DIFFERENCE'),
                 rect_path(x_in, e - lift, cx - R + s['ring'] + 2, e + 1 - lift), 'UNION')
    out = dict(ring=ring, inner=inner, j=j, eqL=eqL)
    if s.get('right_stub', True):
        eqR = rect_path(st + 1 + s['gap'], e, cx + R - s['ring'] / 2, e + 1)
        if lift:
            eqR = op(op(eqR, rect_path(cx + R - s['ring'] - 2, e - 1, cx + R, e + 2), 'DIFFERENCE'),
                     rect_path(cx + R - s['ring'] - 2, e - lift, cx + R - s['ring'] / 2, e + 1 - lift), 'UNION')
        out['eqR'] = eqR
    return out

def pixel16(s):
    q = pixel16_parts(s); acc = q['ring']
    for k in ('j', 'eqL', 'eqR'):
        if k in q: acc = op(acc, q[k], 'UNION')
    return geom.clean(acc, min_len=0.02), q


# ---------------------------------------------------------------- round 3: pixel cuts for 16 / 24 / 32 / 48 px
# Every cut is a separate drawing on the pixel grid of its target size. All straight edges lie on whole pixels; the
# curved equator of the master becomes a staircase of whole pixels (no half-covered rows on the arms).
def fit_levels(ideal, min_tread=3, end_min=2, end_level=None):
    """quantise an arm's ideal top edge (floats, one per column, ordered from the ring towards the stem) into a
    staircase of whole rows: every step is exactly 1 row, every tread is >= min_tread px (the stem-end tread
    >= end_min). A tread narrower than 3 px at the ring would leave a 1-2 px slot (notch) under it, walled in by the
    ring and the next step. Least squares over all admissible compositions; end_level fixes the stem-end row."""
    n = len(ideal)
    def comps(rest, first):
        if rest == 0:
            yield []
            return
        for w in range(1, rest + 1):
            last = w == rest
            lo = min_tread if (first or not last) else end_min
            if w < lo and not (first and last):
                continue
            for tail in comps(rest - w, False):
                yield [w] + tail
    best = None
    for parts in comps(n, True):
        if len(parts) == 1 and parts[0] < 1:
            continue
        off = [i for i, w in enumerate(parts) for _ in range(w)]
        if end_level is None:
            l0 = round(sum(v - o for v, o in zip(ideal, off)) / n)
        else:
            l0 = end_level - (len(parts) - 1)
        err = sum((l0 + o - v) ** 2 for v, o in zip(ideal, off))
        if best is None or err < best[0] - 1e-9:
            best = (err, [l0 + o for o in off], parts)
    return best[1], best[2]

def stair(master, s, side, end_level=None):
    """rectangles (x0, y0, x1, y1) in px for one equator arm, following the master's curved centreline.
    master: the 64-grid parameter dict, s: dict(N, R, eq_t, x0, x1) with x0..x1 = visible arm columns in px.
    s['axis_px'] (the pixel stem's centre) maps every column to the master by its distance from the J axis, so both
    arms are sampled symmetrically about the stem (the master's equator is centred on the J axis).
    The rows come from fit_levels(): whole-row steps, treads >= 3 px at the ring (no notches under the arm)."""
    N, R = s['N'], s['R']
    off = N / 2 - R; k = 2 * R / 64.0
    t = s['eq_t']
    m_axis = master['stem_r'] - master['line'] / 2
    cols = list(range(int(s['x0']), int(s['x1'])))
    ideal = []
    for c in cols:
        if 'axis_px' in s:
            gx = m_axis + (c + 0.5 - s['axis_px']) / k
        else:
            gx = (c + 0.5 - off) / k
        ideal.append(off + k * eq_centre_y(master, gx) + s.get('eq_dy', 0.0) - t / 2)
    if side == 'R':
        cols.reverse(); ideal.reverse()                      # always ordered ring -> stem
    if 'eq_rows' in s:                                      # explicit rows (ring -> stem), for hand-tuned cuts
        lv = list(s['eq_rows'][side]); parts = None
    else:
        lv, parts = fit_levels(ideal, s.get('min_tread', 3), s.get('end_tread', 2), end_level)
    if side == 'R':
        cols.reverse(); lv.reverse()
    rects = []
    for c, top in zip(cols, lv):
        if rects and rects[-1][1] == top and rects[-1][2] == c:
            rects[-1] = (rects[-1][0], top, c + 1, top + t)
        else:
            rects.append((c, top, c + 1, top + t))
    # extend the outer end into the ring material (hidden there; avoids a seam at the curved inner edge)
    if side == 'L':
        x, y0, x1, y1 = rects[0]; rects[0] = (off + s['ring'] / 2, y0, x1, y1)
    else:
        x0, y0, x, y1 = rects[-1]; rects[-1] = (x0, y0, N - off - s['ring'] / 2, y1)
    return rects

def pixel_j(s):
    """J on whole pixels: stem [sx0, sx1], hook [hx0, hx1], bottom row band [by0, by1], terminal top `term`;
    the outer bottom corners are chamfered by `ch` px (45 deg, reads as round at this size), the inner corner by `chi`.
    sq=True: the outer corners are cut as whole pixels (a 1-px step, no half-covered pixel)."""
    sx0, sx1, hx0, hx1, by0, by1, tm = s['sx0'], s['sx1'], s['hx0'], s['hx1'], s['by0'], s['by1'], s['term']
    top = s['stem_top']; ch = s.get('ch', 1); chs = s.get('chs', ch); chi = s.get('chi', 0)
    c = Contours()
    c.M(sx0, top).L(sx1, top)
    if s.get('sq'):
        c.L(sx1, by1 - chs).L(sx1 - chs, by1 - chs).L(sx1 - chs, by1).L(hx0 + ch, by1).L(hx0 + ch, by1 - ch).L(hx0, by1 - ch)
    else:
        c.L(sx1, by1 - chs).L(sx1 - chs, by1).L(hx0 + ch, by1).L(hx0, by1 - ch)
    c.L(hx0, tm).L(hx1, tm)
    c.L(hx1, by0 - chi).L(hx1 + chi, by0).L(sx0 - chi, by0).L(sx0, by0 - chi)
    return c.Z().p

def pixel_cut(master, s):
    """s: N (tile px), R, ring, pole, eq_t, eq_gap, J = 'curve' (jmark j_path params in px) or 'poly' (pixel_j),
    right_stub. Returns (union path, parts) - parts are compatible with clearances_of()."""
    N, R = s['N'], s['R']; c0 = N / 2
    outer = ellipse_path(c0, c0, R, R)
    inner = ellipse_path(c0, c0, R - s['ring'], R - s['pole'])
    ring = op(outer, inner, 'DIFFERENCE')
    if s['J'] == 'curve':
        jp = dict(s['j']); j, ji = j_path(jp)
        sl, sr, boti = ji['sl'], ji['sr'], ji['boti']
    else:
        j = pixel_j(s['j']); sl, sr, boti = s['j']['sx0'], s['j']['sx1'], s['j']['by0']
    inner_x = c0 - (R - s['ring'])
    axis = dict(axis_px=(sl + sr) / 2) if s.get('on_axis', True) else {}
    sL = dict(s, x0=math.floor(inner_x), x1=sl - s['eq_gap'], **axis)
    eqL = None; rects = stair(master, sL, 'L')
    for r in rects:
        e = rect_path(*r); eqL = e if eqL is None else op(eqL, e, 'UNION')
    out = dict(ring=ring, inner=inner, j=j, eqL=eqL, ji=dict(sl=sl, sr=sr, boti=boti), rects=list(rects))
    if s.get('right_stub', True):
        sR = dict(s, x0=sr + s['eq_gap'], x1=math.ceil(N - inner_x), **axis)
        eqR = None; rr = stair(master, sR, 'R', end_level=None if s.get('free_stub') else rects[-1][1])
        for r in rr:
            e = rect_path(*r); eqR = e if eqR is None else op(eqR, e, 'UNION')
        out['eqR'] = eqR; out['rects'] += rr
    acc = ring
    for k in ('j', 'eqL', 'eqR'):
        if k in out: acc = op(acc, out[k], 'UNION')
    return geom.clean(acc, min_len=0.02), out
