#!/usr/bin/env python3
"""JG-Monogramm – parametrischer Build des Logo-Konzepts.

    python3 -I build.py                      # schreibt alle Abgabedateien neben dieses Skript
    python3 -I build.py --out iter/v1 --set stroke=15 gap=10   # Variante in Unterordner

Konstruktion (Einheiten: Markenhöhe = 100, Quadrat 100 x 100):
  * Kreisrunde Schale des G: Außendurchmesser 100, eine einzige Strichstärke `stroke` (15.5).
  * Der Bogen läuft von 3 Uhr im Uhrzeigersinn über 6 und 9 Uhr bis exakt 12 Uhr (270 Grad) und
    endet dort mit senkrechtem Schnitt auf der Mittelachse. Das obere rechte Viertel bleibt offen.
  * J-Stamm: tangential an der rechten Seite, vom oberen Rand (gleiche Höhe wie der Scheitel) bis
    zum Äquator; dort geht er ohne Knick in den unteren Bogen über - der Haken des J wird zur Schale.
  * G-Sporn: Äquatorlinie vom Stamm nach innen bis zur Kreismitte. Spornende und Terminal-Schnitt
    liegen auf derselben Senkrechten (impliziter Meridian).
  Die ganze Marke ist EIN geschlossener Pfad (keine Überlappungen, keine Nähte).
"""
import sys, os, json, math, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = 'source/werkzeuge'
FONTS = 'fonts'
sys.path.insert(0, TOOLS)
from shapes import _f as f  # noqa: E402

FONT = f'{FONTS}/InterTight-700.ttf'
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'

WHITE = '#f2f4f7'; SILVER = '#c9ced6'; SILVER_DARK = '#6f7783'; BLACK = '#060606'

# ---------------- Parameter ----------------
P = dict(
    stroke=15.5,    # Strichstärke (alle Striche gleich), Einheiten von H/100 (= 0.155 H, > 1/16 H)
    term=270.0,     # Terminalwinkel in Grad (0 = 3 Uhr, im Uhrzeigersinn); 270 = 12 Uhr
    gap=11.0,       # nur wenn term=0: waagerechter Schlitz zwischen Terminal und Stamm
    spur=0.0,       # Ende des Sporns relativ zur Mitte, in Einheiten des Innenradius (0 = Mitte)
    stem_ext=0.0,   # J-Stamm über die Schale hinaus (Anteil von H) - 0, sonst liest man ein "d"
    ov=0.0,         # Stamm-Kopf unter dem Scheitel (0: Kopf und Terminal auf einer Linie)
    k_mark=1.3,     # Markenhöhe / Versalhöhe
    gap_c=0.6,      # Abstand Marke -> Wortmarke / Versalhöhe
    stack_k=2.2,    # gestapelt: Markenhöhe / Versalhöhe
    stack_gap=0.75, # gestapelt: Abstand Marke -> Wortmarke / Versalhöhe
    tracking=0.3,   # Tracking der Wortmarke in em
    weight=700,
    light_mark=BLACK,        # Marke auf hellem Grund
    light_glob=BLACK,        # "GLOBAL" auf hellem Grund
)

# ---------------- Marke ----------------
def monogram(cx, cy, H, p=P):
    """Ein geschlossener Pfad. Rückgabe (d, bbox)."""
    s = H / 100.0
    w = p['stroke'] * s
    Ro = H / 2.0; Ri = Ro - w
    gap = p['gap'] * s
    yt = cy - Ro - p['stem_ext'] * H + (p['ov'] * s if p['stem_ext'] == 0 else 0)
    xc = cx + Ri - gap                       # senkrechter Terminal-Schnitt
    if p.get('term', 0):
        xc = cx + Ro * math.cos(math.radians(p['term']))
    dx = xc - cx
    yo = math.sqrt(Ro * Ro - dx * dx); yi = math.sqrt(Ri * Ri - dx * dx)
    p1x = cx + math.sqrt(Ri * Ri - (w / 2) ** 2); p1y = cy + w / 2
    xs = cx + p['spur'] * Ri
    d = (f"M{f(cx+Ri)} {f(yt)}H{f(cx+Ro)}V{f(cy)}"
         f"A{f(Ro)} {f(Ro)} 0 1 1 {f(xc)} {f(cy-yo)}"
         f"V{f(cy-yi)}"
         f"A{f(Ri)} {f(Ri)} 0 1 0 {f(p1x)} {f(p1y)}"
         f"H{f(xs)}V{f(cy-w/2)}H{f(cx+Ri)}Z")
    bbox = (cx - Ro, min(yt, cy - Ro), cx + Ro, cy + Ro)
    return d, bbox

# ---------------- Text ----------------
def textpath(text, font, size, tracking, x=0, y=0, kern=True):
    cmd = ['python3', '-I', f'{TOOLS}/textpath.py', '--text', text, '--font', font, '--size', str(size),
           '--tracking', str(tracking), '--x', str(x), '--y', str(y)]
    if kern: cmd.append('--kern')
    o = json.loads(subprocess.check_output(cmd))
    o['d'] = round_d(o['d'])
    return o

def round_d(d):
    return re.sub(r'-?\d+\.\d+', lambda m: f(float(m.group(0))), d)

def path_bbox(d):
    toks = re.findall(r'[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?', d)
    xs, ys = [], []
    cmd = None; i = 0; cur = (0, 0)
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd in 'Zz': continue
            continue
        if cmd in ('M', 'L'):
            cur = (float(toks[i]), float(toks[i+1])); i += 2
        elif cmd == 'H':
            cur = (float(toks[i]), cur[1]); i += 1
        elif cmd == 'V':
            cur = (cur[0], float(toks[i])); i += 1
        elif cmd == 'Q':
            xs.append(float(toks[i])); ys.append(float(toks[i+1]))
            cur = (float(toks[i+2]), float(toks[i+3])); i += 4
        elif cmd == 'C':
            xs += [float(toks[i]), float(toks[i+2])]; ys += [float(toks[i+1]), float(toks[i+3])]
            cur = (float(toks[i+4]), float(toks[i+5])); i += 6
        else:
            raise ValueError('unsupported path command ' + str(cmd))
        xs.append(cur[0]); ys.append(cur[1])
    return (min(xs), min(ys), max(xs), max(ys))

def union(*bbs):
    return (min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs))

def wordmark(size, tracking, x=0, y=0, weight=700):
    font = f'{FONTS}/InterTight-{weight}.ttf'
    full = textpath('JAGA GLOBAL', font, size, tracking, x, y)
    gx = full['glyphs'][5]['x']
    a = textpath('JAGA', font, size, tracking, x, y)
    b = textpath('GLOBAL', font, size, tracking, gx, y)
    return dict(jaga=a['d'], glob=b['d'], bbox=union(path_bbox(a['d']), path_bbox(b['d'])),
                cap=full['capHeight'], width=full['width'])

# ---------------- SVG ----------------
def svg(paths, bbox, pad_ratio=0.04):
    x0, y0, x1, y1 = bbox; h = y1 - y0; pad = h * pad_ratio
    vb = f"{f(x0-pad)} {f(y0-pad)} {f(x1-x0+2*pad)} {f(h+2*pad)}"
    body = ''.join(f'<path fill="{c}" d="{d}"/>' for c, d in paths)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{body}</svg>\n'

def write(path, s):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh: fh.write(s)
    print('wrote', path)

# ---------------- Layouts ----------------
def build_mark(color, p=P):
    d, bb = monogram(50, 50, 100, p)
    return svg([(color, d)], bb)

def build_lockup(col, p=P):
    size = 100
    wm0 = wordmark(size, p['tracking'], 0, 0, p['weight'])
    C = wm0['cap']; Hm = p['k_mark'] * C
    cy = -C / 2.0
    d_mark, mb = monogram(Hm / 2.0, cy, Hm, p)
    shift = mb[2] + p['gap_c'] * C - wm0['bbox'][0]
    wm = wordmark(size, p['tracking'], shift, 0, p['weight'])
    bb = union(mb, wm['bbox'])
    return svg([(col['mark'], d_mark), (col['jaga'], wm['jaga']), (col['glob'], wm['glob'])], bb)

def build_stacked(col, p=P, subline=True):
    size = 100
    wm = wordmark(size, p['tracking'], 0, 0, p['weight'])
    C = wm['cap']; W = wm['bbox'][2] - wm['bbox'][0]
    mid = (wm['bbox'][0] + wm['bbox'][2]) / 2.0
    Hm = p['stack_k'] * C
    gap = p['stack_gap'] * C
    cy = -C - gap - Hm / 2.0
    d_mark, mb = monogram(mid, cy, Hm, p)
    paths = [(col['mark'], d_mark), (col['jaga'], wm['jaga']), (col['glob'], wm['glob'])]
    bb = union(mb, wm['bbox'])
    if subline:
        sub = textpath('WEBDESIGN · NORDHORN', MONO, 1, 0.16, 0, 0, kern=False)  # Breite messen
        # Zielbreite: Unterzeile so breit wie die Wortmarke
        ssize = W / sub['width']
        ssize = min(ssize, 0.62 * C)       # nicht zu groß werden lassen
        sub = textpath('WEBDESIGN · NORDHORN', MONO, ssize, 0.16, 0, 0, kern=False)
        sb = path_bbox(sub['d'])
        sx = mid - (sb[0] + sb[2]) / 2.0
        sy = 0.95 * C + sub['capHeight']
        sub = textpath('WEBDESIGN · NORDHORN', MONO, ssize, 0.16, sx, sy, kern=False)
        paths.append((col['sub'], sub['d']))
        bb = union(bb, path_bbox(sub['d']))
    return svg(paths, bb)

DARK = dict(mark=SILVER, jaga=WHITE, glob=SILVER, sub=SILVER_DARK)

def main():
    args = sys.argv[1:]
    out = HERE; p = dict(P)
    i = 0
    while i < len(args):
        if args[i] == '--out': out = os.path.join(HERE, args[i+1]); i += 2
        elif args[i] == '--set':
            i += 1
            while i < len(args) and '=' in args[i]:
                k, v = args[i].split('=', 1)
                p[k] = v if v.startswith('#') else float(v)
                i += 1
        else: raise SystemExit('unknown arg ' + args[i])
    p['weight'] = int(p['weight'])
    light = dict(mark=p['light_mark'], jaga=BLACK, glob=p['light_glob'], sub=SILVER_DARK)
    write(f'{out}/mark.svg', build_mark(SILVER, p))
    write(f'{out}/mark-light.svg', build_mark(light['mark'], p))
    write(f'{out}/logo-dark.svg', build_lockup(DARK, p))
    write(f'{out}/logo-light.svg', build_lockup(light, p))
    write(f'{out}/stacked-dark.svg', build_stacked(DARK, p))
    with open(f'{out}/params.json', 'w') as fh: json.dump(p, fh, indent=1)

if __name__ == '__main__':
    main()
