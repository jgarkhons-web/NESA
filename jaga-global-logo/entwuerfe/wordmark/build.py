#!/usr/bin/env python3
"""build.py – Konzept „wordmark" (O-Globus) für JAGA Global.

Rein typografisches Logo: „JAGA GLOBAL" in Inter Tight als Pfade (textpath.py).
EIN gezeichnetes Detail: das O in GLOBAL trägt einen Meridian (Linse) und wird
dadurch zum Globus – und ist zugleich die alleinstehende Marke (mark.svg).

Aufruf:  python3 -I build.py            → schreibt alle Abgabedateien in diesen Ordner
         python3 -I build.py --iter N   → zusätzlich Varianten in iter/ (Vergleich)
Alle Maße in Einheiten der Schriftgröße 100 (Versalhöhe 72.754).
"""
import sys, os, json, subprocess, math

TOOLS = 'source/werkzeuge'
FONTS = 'fonts'
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
from shapes import _f                      # Zahlenformat (≤ 3 Dezimalen)
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen

# ------------------------------------------------------------------ Parameter
P = dict(
    weight=700,        # Inter Tight Gewicht der Wortmarke
    size=100,          # Schriftgröße der Konstruktion
    tracking=0.28,     # em (Brief: 0.18–0.32)
    lens_w=6.0,        # Strichstärke Meridian seitlich (≈ 1/12.5 der O-Höhe; O-Stege sind 15.6 / 13.6)
    lens_rx=6.8,       # Mittellinien-Halbachse des Meridians (horizontal)
    lens_overlap=6.0,  # wie weit die Außenkontur des Meridians oben/unten in den O-Ring hineinläuft
    lens_pole=-0.4,    # <0: das Loch läuft in den Ring hinein und wird von dessen Innenkante flach gekappt (klassischer Meridian)
    lens_flip=True,    # Laufrichtung der Linsenkonturen (wird empirisch geprüft)
    lens_mode='lens',  # 'lens' = voller Meridian | 'arc' = nur vordere Meridianhälfte | 'float' = Linse ohne Polkontakt
    equator=False,     # zusätzliche Äquatorlinie? (Vergleichsvariante)
    pad_pct=0.04,      # Rand im viewBox (Anteil der Höhe)
)
DARK = dict(word='#f2f4f7', accent='#c9ced6', mark='#c9ced6')
LIGHT = dict(word='#060606', accent='#6f7783', mark='#6f7783')   # O folgt GLOBAL
LIGHT_MARK = '#060606'                                               # Marke allein auf Weiß
GRAD = 'linear-gradient(100deg,#8d95a1 0%,#f0f2f6 38%,#c9ced6 62%,#7a828e 100%)'  # nur Doku

# ------------------------------------------------------------------ Helfer
def font_path(weight):
    return f'{FONTS}/InterTight-{weight}.ttf'

def tp(text, x=0.0, y=0.0, size=None, tracking=None, font=None, kern=True):
    """Wortmarke als Pfad über textpath.py (JSON)."""
    size = P['size'] if size is None else size
    tracking = P['tracking'] if tracking is None else tracking
    font = font or font_path(P['weight'])
    cmd = ['python3', '-I', f'{TOOLS}/textpath.py', '--text', text, '--font', font,
           '--size', str(size), '--tracking', str(tracking), '--x', str(x), '--y', str(y)]
    if kern: cmd.append('--kern')
    out = json.loads(subprocess.check_output(cmd, text=True))
    out['d'] = round_d(out['d'])
    return out

_NUM = None
def round_d(d):
    """Alle Zahlen einer Pfadangabe auf ≤ 3 Dezimalen runden (Glyphpfade sind absolute M/L/Q/C)."""
    global _NUM
    import re
    if _NUM is None: _NUM = re.compile(r'-?\d+\.\d+')
    return _NUM.sub(lambda m: _f(float(m.group(0))), d)

def o_boxes(weight, size, x, y):
    """Äußere und innere Kontur-Box des Glyphs O (SVG-Koordinaten, Grundlinie y)."""
    f = TTFont(font_path(weight)); gs = f.getGlyphSet(); cmap = f.getBestCmap()
    sc = size / f['head'].unitsPerEm
    rp = RecordingPen(); gs[cmap[ord('O')]].draw(rp)
    contours, cur = [], []
    for op, args in rp.value:
        if op == 'moveTo': cur = [args[0]]
        elif op == 'lineTo': cur.append(args[0])
        elif op == 'qCurveTo': cur.extend([a for a in args if a is not None])
        elif op == 'curveTo': cur.extend(args)
        elif op == 'closePath': contours.append(cur); cur = []
    boxes = []
    for c in contours:
        xs = [x + p[0]*sc for p in c]; ys = [y - p[1]*sc for p in c]
        boxes.append((min(xs), min(ys), max(xs), max(ys)))
    boxes.sort(key=lambda b: -(b[2]-b[0]))   # größte zuerst = Außenkontur
    return boxes[0], boxes[1]

def glyph_bbox(ch, weight=None, size=None):
    """Bounding-Box eines Glyphs relativ zum Ursprung (SVG-Koordinaten, Grundlinie 0)."""
    weight = weight or P['weight']; size = size or P['size']
    from fontTools.pens.boundsPen import BoundsPen
    f = TTFont(font_path(weight)); gs = f.getGlyphSet(); cmap = f.getBestCmap()
    sc = size / f['head'].unitsPerEm; bp = BoundsPen(gs); gs[cmap[ord(ch)]].draw(bp)
    x0, y0, x1, y1 = bp.bounds
    return (x0*sc, -y1*sc, x1*sc, -y0*sc)

def _smooth_closed(pts):
    n = len(pts); d = f"M{_f(pts[0][0])} {_f(pts[0][1])}"
    for i in range(n):
        p0 = pts[(i-1) % n]; p1 = pts[i]; p2 = pts[(i+1) % n]; p3 = pts[(i+2) % n]
        b1 = (p1[0] + (p2[0]-p0[0])/6, p1[1] + (p2[1]-p0[1])/6)
        b2 = (p2[0] - (p3[0]-p1[0])/6, p2[1] - (p3[1]-p1[1])/6)
        d += f"C{_f(b1[0])} {_f(b1[1])} {_f(b2[0])} {_f(b2[1])} {_f(p2[0])} {_f(p2[1])}"
    return d + "Z"

def ellipse_path(cx, cy, rx, ry, sweep):
    return (f"M{_f(cx-rx)} {_f(cy)}a{_f(rx)} {_f(ry)} 0 1 {sweep} {_f(2*rx)} 0"
            f"a{_f(rx)} {_f(ry)} 0 1 {sweep} {_f(-2*rx)} 0Z")

def lens(cx, cy, rx_o, ry_o, rx_i, ry_i, flip=False):
    """Meridian: zwei echte Ellipsen (Außenkontur, Loch) mit entgegengesetzter Laufrichtung.
    Die Laufrichtung muss zu den Glyphkonturen von Inter Tight passen, damit O und
    Meridian in EINEM Pfad (nonzero) verschmelzen (flip=True dreht beide um)."""
    so, si = (1, 0) if flip else (0, 1)
    return ellipse_path(cx, cy, rx_o, ry_o, so) + ellipse_path(cx, cy, rx_i, ry_i, si)

def arc_band(cx, cy, rx_o, ry_o, m, side=-1, flip=False):
    """Halber Meridian (vordere Hälfte) als Band konstanter Stärke m; side=-1 links, +1 rechts."""
    rx_i, ry_i = rx_o - m, ry_o - m
    sw_o = 0 if side < 0 else 1
    sw_i = 1 - sw_o
    if flip: sw_o, sw_i = sw_i, sw_o
    # Außenbogen von oben nach unten über die gewählte Seite, Innenbogen zurück
    if not flip:
        return (f"M{_f(cx)} {_f(cy-ry_o)}A{_f(rx_o)} {_f(ry_o)} 0 0 {sw_o} {_f(cx)} {_f(cy+ry_o)}"
                f"L{_f(cx)} {_f(cy+ry_i)}A{_f(rx_i)} {_f(ry_i)} 0 0 {sw_i} {_f(cx)} {_f(cy-ry_i)}Z")
    return (f"M{_f(cx)} {_f(cy-ry_i)}A{_f(rx_i)} {_f(ry_i)} 0 0 {sw_i} {_f(cx)} {_f(cy+ry_i)}"
            f"L{_f(cx)} {_f(cy+ry_o)}A{_f(rx_o)} {_f(ry_o)} 0 0 {sw_o} {_f(cx)} {_f(cy-ry_o)}Z")

def ccw_bar(x, y, w, h):
    """Rechteck gegen den Uhrzeigersinn (Bildschirm)."""
    return f"M{_f(x)} {_f(y)}v{_f(h)}h{_f(w)}v{_f(-h)}Z"

def fmt(v): return _f(round(v, 3))

# ------------------------------------------------------------------ Bausteine
def globe_o(x, y, size=None, weight=None, p=None):
    """Das O von GLOBAL mit Meridian. x = Glyph-Ursprung, y = Grundlinie.
    Liefert dict(d, bbox, cx, cy, geometry)."""
    p = p or P; size = size or p['size']; weight = weight or p['weight']
    s = size / p['size']                     # Skalierung der Linsenparameter
    g = tp('O', x, y, size=size, font=font_path(weight))
    outer, inner = o_boxes(weight, size, x, y)
    cx = (outer[0]+outer[2])/2; cy = (outer[1]+outer[3])/2
    wc = inner[2]-inner[0]; hc = inner[3]-inner[1]
    m = p['lens_w']*s; rx = p['lens_rx']*s; ov = p['lens_overlap']*s
    rx_o = rx + m/2; rx_i = rx - m/2
    ry_o = hc/2 + ov                 # Außenkontur läuft in den Ring (bleibt innerhalb der Außenkante)
    ry_i = hc/2 - m*p['lens_pole']   # Loch endet lens_pole·m unter der Gegenkante → Steg am Pol
    assert ry_o < (outer[3]-outer[1])/2 - 1, 'Meridian ragt über den O-Ring hinaus'
    mode = p.get('lens_mode', 'lens')
    if mode == 'arc':
        d = g['d'] + arc_band(cx, cy, rx_o, hc/2 + m + 1.5*s, m, side=p.get('arc_side', -1), flip=p.get('arc_flip', False))
    elif mode == 'float':
        gp = p.get('float_gap', 6.0)*s
        d = g['d'] + lens(cx, cy, rx_o, hc/2 - gp, rx_i, hc/2 - gp - m*p['lens_pole'], p['lens_flip'])
    else:
        d = g['d'] + lens(cx, cy, rx_o, ry_o, rx_i, ry_i, p['lens_flip'])
    if p['equator']:
        d += ccw_bar(inner[0]-1*s, cy-m/2, wc+2*s, m)
    geo = dict(O_w=outer[2]-outer[0], O_h=outer[3]-outer[1], stem=(outer[2]-outer[0]-wc)/2,
               hbar=(outer[3]-outer[1]-hc)/2, counter_w=wc, counter_h=hc, lens_w=m,
               lens_outer_w=2*rx_o, lens_inner_w=2*rx_i, gap=(wc-2*rx_o)/2, pole_web=m*p['lens_pole'], overlap=ov)
    return dict(d=d, bbox=outer, cx=cx, cy=cy, geo=geo)

def wordmark(x, y, size=None, tracking=None, weight=None, p=None):
    """„JAGA GLOBAL" – drei Pfade: jaga, glbal (ohne O), globe (O mit Meridian)."""
    p = p or P; size = size or p['size']; tracking = p['tracking'] if tracking is None else tracking
    weight = weight or p['weight']; font = font_path(weight)
    full = tp('JAGA GLOBAL', x, y, size=size, tracking=tracking, font=font)
    gx = {i: gl['x'] for i, gl in enumerate(full['glyphs'])}
    jaga = tp('JAGA', gx[0], y, size=size, tracking=tracking, font=font)
    gl = tp('GL', gx[5], y, size=size, tracking=tracking, font=font)
    bal = tp('BAL', gx[8], y, size=size, tracking=tracking, font=font)
    globe = globe_o(gx[7], y, size=size, weight=weight, p=p)
    cap = full['capHeight']
    # Box: Überhänge des O (±0.98 bei 100) mitnehmen
    o_ov = globe['bbox'][3] - y
    return dict(jaga=jaga['d'], glbal=gl['d'] + ' ' + bal['d'], globe=globe['d'],
                x0=x + full['glyphs'][0]['x'] - x, x1=x + full['width'], width=full['width'],
                cap=cap, top=y-cap-o_ov, bottom=y+o_ov, globe_bbox=globe['bbox'], geo=globe['geo'],
                jaga_end=gx[3] + jaga['glyphs'][-1]['adv'], global_start=gx[5], adv_L=full['glyphs'][-1]['adv'])

def svg(vb, body, w=None, h=None):
    x, y, ww, hh = vb
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{fmt(x)} {fmt(y)} {fmt(ww)} {fmt(hh)}">'
            f'\n{body}\n</svg>\n')

def path(d, fill): return f'<path fill="{fill}" d="{d}"/>'

# ------------------------------------------------------------------ Dateien
def build_logo(colors, two_tone=True, p=None):
    p = p or P
    wm = wordmark(0, 100, p=p)
    # Tatsächliche horizontale Ausdehnung über Glyph-Boxen: J beginnt bei 0.68, L endet bei adv-Seitenlage.
    h = wm['bottom'] - wm['top']; pad = h * p['pad_pct']
    # linke/rechte Kante exakt aus den Glyph-Boxen von J und L
    left = glyph_bbox('J', p['weight'])[0]; right = wm['width'] - (wm['adv_L'] - glyph_bbox('L', p['weight'])[2])
    vb = (left - pad, wm['top'] - pad, right - left + 2*pad, h + 2*pad)
    body = [path(wm['jaga'], colors['word']),
            path(wm['glbal'], colors['accent'] if two_tone else colors['word']),
            path(wm['globe'], colors['mark'] if two_tone else colors['word'])]
    return svg(vb, '\n'.join(body)), wm

def build_mark(color, p=None, equator=None):
    p = dict(p or P)
    if equator is not None: p['equator'] = equator
    gb = globe_o(0, 100, p=p)
    x0, y0, x1, y1 = gb['bbox']; h = y1 - y0; pad = h * p['pad_pct']
    # auf Ursprung verschieben: Marke neu bei x so, dass bbox.min = pad
    gb = globe_o(pad - x0, 100, p=p)
    x0, y0, x1, y1 = gb['bbox']
    vb = (0, y0 - pad, (x1 - x0) + 2*pad, h + 2*pad)
    return svg(vb, path(gb['d'], color)), gb

def build_stacked(colors, p=None):
    """JAGA groß / GLOBAL (mit O-Globus) auf gleiche Breite gesetzt / Unterzeile JetBrains Mono."""
    p = p or P
    y1 = 100
    big = tp('JAGA', 0, y1, size=100, tracking=p['tracking'])
    small_probe = tp('GLOBAL', 0, 0, size=100, tracking=p['tracking'])
    # GLOBAL soll exakt die Breite von JAGA bekommen (optisch: Glyphkanten)
    jaga_w = big['width'] - 0.68 - 2.3
    s2 = 100 * jaga_w / (small_probe['width'] - 3.37 - 2.3)
    cap1 = big['capHeight']
    gap = cap1 * 0.42
    y2 = y1 + gap + small_probe['capHeight']*s2/100 + 0.98*s2/100
    wmG = tp('GL', 0, y2, size=s2, tracking=p['tracking'])
    full = tp('GLOBAL', 0, y2, size=s2, tracking=p['tracking'])
    gx = [g['x'] for g in full['glyphs']]
    bal = tp('BAL', gx[3], y2, size=s2, tracking=p['tracking'])
    globe = globe_o(gx[2], y2, size=s2, p=p)
    xoff = 0.68 - 3.37*s2/100          # linke Kanten bündig
    # Unterzeile
    sub_size = cap1 * 0.19 / 0.73
    sub = tp('WEBDESIGN · NORDHORN', 0, 0, size=sub_size, tracking=0.16, font=MONO, kern=False)
    sub_w = sub['width']
    y3 = y2 + cap1*0.5 + sub['capHeight']
    total_w = jaga_w
    sub_x = 0.68 + (total_w - sub_w)/2
    sub = tp('WEBDESIGN · NORDHORN', sub_x, y3, size=sub_size, tracking=0.16, font=MONO, kern=False)
    top = y1 - cap1 - 0.98; bottom = y3 + 1
    h = bottom - top; pad = h * p['pad_pct']
    left = 0.68; right = 0.68 + total_w
    vb = (left - pad, top - pad, total_w + 2*pad, h + 2*pad)
    body = [path(big['d'], colors['word'])]
    # GLOBAL-Pfade um xoff verschieben: einfach erneut mit x=xoff erzeugen
    wmG = tp('GL', xoff, y2, size=s2, tracking=p['tracking'])
    full = tp('GLOBAL', xoff, y2, size=s2, tracking=p['tracking'])
    gx = [g['x'] for g in full['glyphs']]
    bal = tp('BAL', gx[3], y2, size=s2, tracking=p['tracking'])
    globe = globe_o(gx[2], y2, size=s2, p=p)
    body.append(path(wmG['d'] + ' ' + bal['d'], colors['accent']))
    body.append(path(globe['d'], colors['mark']))
    body.append(path(sub['d'], colors['accent']))
    return svg(vb, '\n'.join(body))

def write(name, content, folder=HERE):
    fn = os.path.join(folder, name)
    with open(fn, 'w', encoding='utf-8') as f: f.write(content)
    return fn

def main():
    args = sys.argv[1:]
    out = []
    s, wm = build_logo(DARK, two_tone=True);  out.append(write('logo-dark.svg', s))
    s, _ = build_logo(LIGHT, two_tone=True);  out.append(write('logo-light.svg', s))
    s, gb = build_mark(DARK['mark']);         out.append(write('mark.svg', s))
    s, _ = build_mark(LIGHT_MARK);            out.append(write('mark-light.svg', s))
    out.append(write('stacked-dark.svg', build_stacked(DARK)))
    print(json.dumps(dict(geometry={k: round(v, 2) for k, v in wm['geo'].items()},
                          cap=wm['cap'], width=round(wm['width'], 2)), indent=1))
    if '--iter' in args:
        it = os.path.join(HERE, 'iter'); os.makedirs(it, exist_ok=True)
        # Vergleichsvarianten
        s, _ = build_logo(dict(word='#f2f4f7', accent='#f2f4f7', mark='#c9ced6'), True); write('v-onlyO-silver.svg', s, it)
        s, _ = build_logo(DARK, two_tone=False); write('v-mono.svg', s, it)
        s, _ = build_mark('#c9ced6', equator=True); write('v-mark-equator.svg', s, it)
        for w in (600, 800):
            q = dict(P); q['weight'] = w
            s, _ = build_logo(DARK, True, p=q); write(f'v-w{w}.svg', s, it)
            s, _ = build_mark('#c9ced6', p=q); write(f'v-mark-w{w}.svg', s, it)
        for t in (0.22, 0.32):
            q = dict(P); q['tracking'] = t
            s, _ = build_logo(DARK, True, p=q); write(f'v-t{int(t*100)}.svg', s, it)
    for fn in out: print(fn)

if __name__ == '__main__':
    main()
