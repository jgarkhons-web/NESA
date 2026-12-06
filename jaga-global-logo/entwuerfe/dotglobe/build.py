#!/usr/bin/env python3
"""JAGA Global - concept "dotglobe": builds every SVG of the concept from parameters.
Run:  python3 -I build.py            (writes logo-dark.svg, logo-light.svg, mark.svg, mark-light.svg, mark-small*.svg, stacked-dark.svg)
Geometry: geom.py (orthographic dot globe). Wordmark: textpath.py (Inter Tight). Shapes: shapes.py.
"""
import sys, os, json, math, subprocess, re
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = 'source/werkzeuge'
FONTS = 'fonts'
MONO = '/usr/share/fonts/truetype/jetbrains-mono'
sys.path.insert(0, HERE); sys.path.insert(0, TOOLS)
from geom import project, dots, bbox, min_gap, f

# ---------------------------------------------------------------- parameters
P = dict(
    tilt=23.4,            # Earth's axial tilt: north pole tipped toward the viewer
    step=22.5,            # graticule step (16 meridians, parallels every 22.5 deg)
    polar_lons=(0, 67.5, -67.5),   # on the polar parallel (67.5 N) only these meridians carry a dot
    depth_min=0.30,       # a node is drawn when cos(angle to view axis) >= depth_min
    d0=0.12,              # tangential diameter of a centre-facing dot (fraction of R)
    shrink=0.32,          # dots lose up to 32 % diameter toward the limb (sphere shading)
    rmin=0.78,            # radial/tangential axis ratio at the limb (softened foreshortening)
)
# small-size mark (favicon, <= 40 px): same tilt, 10 nodes of a 45-degree graticule, round dots
SMALL = dict(tilt=23.4, nodes=[(90, 0), (45, 0), (45, 45), (45, -45), (0, 0), (0, 45), (0, -45), (-45, 0), (-45, 45), (-45, -45)],
             d0=0.36, shrink=0.0, rmin=1.0)

COL = dict(bg='#060606', text='#f2f4f7', silver='#c9ced6', dim='#9ca2ab', dark='#060606', silver_dark='#6f7783')
PAD = 0.04                # viewBox margin as a fraction of artwork height

# ---------------------------------------------------------------- geometry
def nodes(prm):
    """Graticule nodes (x, y, depth, lat, lon) in unit-sphere coordinates, visible side only."""
    out = []
    if 'nodes' in prm:                      # explicit list (small mark)
        for lat, lon in prm['nodes']:
            x, y, d = project(lat, lon, prm['tilt']); out.append((x, y, d, lat, lon))
        return out
    st = prm['step']
    lats = [90] + [90 - st * k for k in range(1, int(round(180 / st)))] + [-90]
    for lat in lats:
        if abs(lat) >= 90: lons = [0.0]
        elif abs(lat) >= 90 - st - 1e-9: lons = list(prm['polar_lons'])
        else: lons = [st * k for k in range(int(round(360 / st)))]
        for lon in lons:
            lon = ((lon + 180) % 360) - 180
            x, y, d = project(lat, lon, prm['tilt'])
            if d < prm['depth_min'] - 1e-9: continue
            out.append((x, y, d, lat, lon))
    return out

def centroid(dl):
    """Area-weighted centroid of the dot field (used for optical alignment instead of the bbox centre)."""
    A = sum(math.pi * e['at'] * e['ar'] for e in dl)
    return (sum(math.pi * e['at'] * e['ar'] * e['cx'] for e in dl) / A, sum(math.pi * e['at'] * e['ar'] * e['cy'] for e in dl) / A)

def globe(prm, R):
    dl = dots(nodes(prm), R=R, d0=prm['d0'], shrink=prm['shrink'], rmin=prm['rmin'])
    return dl, bbox(dl)

def report(prm, R=100.0, label=''):
    dl, bb = globe(prm, R); h = bb[3] - bb[1]; w = bb[2] - bb[0]
    gap, pair = min_gap(dl); mind = min(2 * e['ar'] for e in dl); maxd = max(2 * e['at'] for e in dl)
    print(f"[{label}] dots={len(dl)} w/h={w/h:.3f}  min gap={gap/h:.4f}h ({gap/h*24:.2f}/24, {gap/h*16:.2f}/16) at {pair}"
          f"  min dot width={mind/h*24:.2f}/24 ({mind/h*16:.2f}/16)  centre dot={maxd/h*16:.2f}/16")
    return dl, bb

# ---------------------------------------------------------------- text
def textpath(text, font, size, tracking, x=0.0, y=0.0):
    out = subprocess.run([sys.executable, '-I', os.path.join(TOOLS, 'textpath.py'), '--text', text, '--font', font,
                          '--size', str(size), '--tracking', str(tracking), '--kern', '--x', str(x), '--y', str(y)],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out); j['d'] = round_path(j['d']); return j

def r3(v): return f(v)

def round_path(d):
    """Round every number in SVG path data to 3 decimals (textpath.py emits raw font coordinates)."""
    return re.sub(r'-?\d+\.\d+', lambda m: f(float(m.group(0))), d)

def svg(vb, body, defs=''):
    x, y, w, h = vb
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{r3(x)} {r3(y)} {r3(w)} {r3(h)}">'
            + (f'<defs>{defs}</defs>' if defs else '') + body + '</svg>')

def silver_gradient(gid, x1, y1, x2, y2):
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{r3(x1)}" y1="{r3(y1)}" x2="{r3(x2)}" y2="{r3(y2)}">'
            '<stop offset="0" stop-color="#8d95a1"/><stop offset="0.38" stop-color="#f0f2f6"/>'
            '<stop offset="0.62" stop-color="#c9ced6"/><stop offset="1" stop-color="#7a828e"/></linearGradient>')

# ---------------------------------------------------------------- builders
def mark_svg(prm, fill, R=100.0, gradient=False):
    dl, bb = globe(prm, R)
    h = bb[3] - bb[1]; pad = PAD * h
    d = ''.join(e['d'] for e in dl)
    defs = ''
    if gradient:
        defs = silver_gradient('s', bb[0], bb[1], bb[2], bb[3]); fill = 'url(#s)'
    return svg((bb[0] - pad, bb[1] - pad, bb[2] - bb[0] + 2 * pad, h + 2 * pad), f'<path d="{d}" fill="{fill}"/>', defs)

def lockup_svg(prm, mark_fill, jaga_fill, global_fill, size=100.0, tracking=0.26, weight=700,
               mark_ratio=1.50, gap_ratio=0.72, stacked=False, sub=None, sub_fill=None, gradient=False):
    font = os.path.join(FONTS, f'InterTight-{weight}.ttf')
    jaga = textpath('JAGA', font, size, tracking); glob = textpath('GLOBAL', font, size, tracking)
    cap = jaga['capHeight']
    # mark scaled so that its artwork height = mark_ratio * cap
    dl, bb = globe(prm, 100.0); mh = bb[3] - bb[1]; mw = bb[2] - bb[0]
    R = 100.0 * mark_ratio * cap / mh
    defs = ''
    if not stacked:
        # mark on the left, optically centred on the cap height (centre of its bbox at baseline - cap/2)
        baseline = 0.0
        mcx = mw * R / 100 / 2; mcy = baseline - cap / 2
        gx0, gy0 = centroid(dl)          # optical centre of the unit mark (R=100)
        mdl = dots(nodes(prm), R=R, d0=prm['d0'], shrink=prm['shrink'], rmin=prm['rmin'],
                   cx0=mcx - (bb[0] + mw / 2) * R / 100, cy0=mcy - gy0 * R / 100)
        mbb = bbox(mdl)
        tx = mbb[2] + gap_ratio * cap
        jaga = textpath('JAGA', font, size, tracking, tx, baseline)
        # word gap: one space advance in Inter Tight is narrow for a tracked wordmark -> use 0.52 em + tracking
        gx = jaga['glyphs'][-1]['x'] + jaga['glyphs'][-1]['adv'] + (0.34 + tracking) * size
        glob = textpath('GLOBAL', font, size, tracking, gx, baseline)
        x0 = mbb[0]; x1 = glob['glyphs'][-1]['x'] + glob['glyphs'][-1]['adv']
        # 'L' has no right side bearing to speak of; measure the actual path extent instead of the advance
        y0 = min(mbb[1], baseline - cap); y1 = max(mbb[3], baseline)
        h = y1 - y0; pad = PAD * h
        if gradient:
            defs = silver_gradient('s', mbb[0], mbb[1], mbb[2], mbb[3]); mark_fill = 'url(#s)'
        body = (f'<path d="{"".join(e["d"] for e in mdl)}" fill="{mark_fill}"/>'
                f'<path d="{jaga["d"]}" fill="{jaga_fill}"/><path d="{glob["d"]}" fill="{global_fill}"/>')
        return svg((x0 - pad, y0 - pad, x1 - x0 + 2 * pad, h + 2 * pad), body, defs), dict(cap=cap, R=R, markbox=mbb)
    else:
        # stacked: mark centred above a single-line wordmark; optional mono subline
        R = R * 2.3 / mark_ratio          # stacked: mark height = 2.3 cap
        jaga = textpath('JAGA', font, size, tracking)
        gx = jaga['glyphs'][-1]['x'] + jaga['glyphs'][-1]['adv'] + (0.34 + tracking) * size
        glob = textpath('GLOBAL', font, size, tracking, gx, 0)
        tw = glob['glyphs'][-1]['x'] + glob['glyphs'][-1]['adv']
        cx = tw / 2
        mdl = dots(nodes(prm), R=R, d0=prm['d0'], shrink=prm['shrink'], rmin=prm['rmin'],
                   cx0=cx - (bb[0] + mw / 2) * R / 100, cy0=0)
        mbb = bbox(mdl)
        baseline = mbb[3] + 1.0 * cap + cap   # gap below mark = 1.0 cap
        jaga = textpath('JAGA', font, size, tracking, 0, baseline); glob = textpath('GLOBAL', font, size, tracking, gx, baseline)
        body = (f'<path d="{"".join(e["d"] for e in mdl)}" fill="{mark_fill}"/>'
                f'<path d="{jaga["d"]}" fill="{jaga_fill}"/><path d="{glob["d"]}" fill="{global_fill}"/>')
        y1 = baseline
        if sub:
            sfont = os.path.join(MONO, 'JetBrainsMono-Medium.ttf'); ssize = size * 0.30
            s = textpath(sub, sfont, ssize, 0.16); sw = s['width']
            sy = baseline + 0.85 * cap + s['capHeight']
            s = textpath(sub, sfont, ssize, 0.16, cx - sw / 2, sy)
            body += f'<path d="{s["d"]}" fill="{sub_fill}"/>'; y1 = sy
        x0 = min(mbb[0], 0); x1 = max(mbb[2], tw); y0 = mbb[1]
        h = y1 - y0; pad = PAD * h
        return svg((x0 - pad, y0 - pad, x1 - x0 + 2 * pad, h + 2 * pad), body), dict(cap=cap, R=R)

def app_icon_svg(prm, size=512, rx=112, scale=0.70, fill='#c9ced6', bg='#060606'):
    """Square app icon / favicon tile: dark rounded square with the SMALL mark (it is what survives 16 px)."""
    dl, bb = globe(prm, 100.0); mh = bb[3] - bb[1]; mw = bb[2] - bb[0]
    R = 100.0 * scale * size / mh
    gx0, gy0 = centroid(dl)
    mdl = dots(nodes(prm), R=R, d0=prm['d0'], shrink=prm['shrink'], rmin=prm['rmin'],
               cx0=size / 2 - (bb[0] + mw / 2) * R / 100, cy0=size / 2 - gy0 * R / 100)
    from shapes import bar
    body = f'<path id="bg" d="{bar(0, 0, size, size, rx)}" fill="{bg}"/><path d="{"".join(e["d"] for e in mdl)}" fill="{fill}"/>'
    return svg((0, 0, size, size), body)

def wordmark_svg(fill_a, fill_b, size=100.0, tracking=0.26, weight=700):
    font = os.path.join(FONTS, f'InterTight-{weight}.ttf')
    jaga = textpath('JAGA', font, size, tracking); cap = jaga['capHeight']
    gx = jaga['glyphs'][-1]['x'] + jaga['glyphs'][-1]['adv'] + (0.34 + tracking) * size
    glob = textpath('GLOBAL', font, size, tracking, gx, 0)
    x1 = glob['glyphs'][-1]['x'] + glob['glyphs'][-1]['adv']; pad = PAD * cap
    return svg((-pad, -cap - pad, x1 + 2 * pad, cap + 2 * pad), f'<path d="{jaga["d"]}" fill="{fill_a}"/><path d="{glob["d"]}" fill="{fill_b}"/>')

def write(name, s):
    open(os.path.join(HERE, name), 'w', encoding='utf-8').write(s); print('wrote', name, len(s), 'bytes')

if __name__ == '__main__':
    report(P, label='mark'); report(SMALL, label='small')
    write('mark.svg', mark_svg(P, COL['silver']))
    write('mark-light.svg', mark_svg(P, COL['dark']))
    write('mark-silver.svg', mark_svg(P, COL['silver'], gradient=True))
    write('mark-small.svg', mark_svg(SMALL, COL['silver']))
    write('mark-small-light.svg', mark_svg(SMALL, COL['dark']))
    s, info = lockup_svg(P, COL['silver'], COL['text'], COL['silver']); write('logo-dark.svg', s)
    s, _ = lockup_svg(P, COL['dark'], COL['dark'], COL['dark']); write('logo-light.svg', s)
    s, _ = lockup_svg(P, COL['silver'], COL['text'], COL['silver'], gradient=True); write('logo-dark-silver.svg', s)
    s, _ = lockup_svg(P, COL['silver'], COL['text'], COL['silver'], stacked=True, sub='WEBDESIGN · NORDHORN', sub_fill=COL['dim']); write('stacked-dark.svg', s)
    s, _ = lockup_svg(P, COL['dark'], COL['dark'], COL['dark'], stacked=True, sub='WEBDESIGN · NORDHORN', sub_fill=COL['silver_dark']); write('stacked-light.svg', s)
    write('wordmark-dark.svg', wordmark_svg(COL['text'], COL['silver']))
    write('wordmark-light.svg', wordmark_svg(COL['dark'], COL['dark']))
    write('app-icon.svg', app_icon_svg(SMALL))
    print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in info.items() if k != 'markbox'}))
