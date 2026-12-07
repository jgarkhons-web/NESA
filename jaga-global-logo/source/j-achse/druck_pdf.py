#!/usr/bin/env python3
"""druck_pdf.py <svg-dir> <druck-dir> '<sizes-json>' <render.js> <tmp-dir>  : print PDFs for the folder druck/ of the
package (called by package_extra.sh). <sizes-json> = build.py --sizes.

  - one vector PDF per print file (FILES below), written directly from the SVG paths: no renderer, no rasterising,
    no fonts, no transparency, deterministic (no dates)
  - page = the SVG viewBox (= "Breite der ganzen Datei" in the README), page width = the print minimum of the family
    (build.py --sizes "print", offset/digital): every PDF opens at its smallest print size ("only make it larger")
  - colours in DeviceCMYK, black as pure K (C0 M0 Y0 K100), never 4-colour black: the print minimum sizes (gap 0.3 mm)
    assume ONE ink; white = no ink (paper / knocked out on a dark background); silver = K 20 (starting value from its
    lightness L* 82.6, to be fixed after a proof, README "Farben"). Any other colour stops the script.
  - check: each PDF is written a second time with every colour as K100 (probe), rendered with pdftoppm and compared
    with the SVG (all fills black) rendered by Chromium (render.js) at the same pixel width: geometry identical
    (anti-aliasing aside), page aspect = viewBox aspect.
SVG input: only <svg> and <path fill="#..." d="..."> with absolute M L H V C Q Z (what build.py and tools/mono.py write);
anything else stops the script.
"""
import sys, os, re, json, zlib, subprocess

CMYK = {'#060606': (0, 0, 0, 1), '#000000': (0, 0, 0, 1),        # black: pure K
        '#f2f4f7': (0, 0, 0, 0), '#ffffff': (0, 0, 0, 0),        # white: no ink
        '#c9ced6': (0, 0, 0, 0.2)}                               # silver: K 20 (starting value, proof)
# (pdf name, svg file relative to the svg dir, family for the print minimum)
FILES = [('logo-light', 'logo-light.svg', 'logo'), ('logo-mono-black', 'mono/logo-mono-black.svg', 'logo'),
         ('logo-mono-white', 'mono/logo-mono-white.svg', 'logo'),
         ('stacked-light', 'stacked-light.svg', 'stacked'), ('stacked-dark', 'stacked-dark.svg', 'stacked'),
         ('stacked-mono-black', 'mono/stacked-mono-black.svg', 'stacked'),
         ('stacked-mono-white', 'mono/stacked-mono-white.svg', 'stacked'),
         ('mark-light', 'mark-light.svg', 'mark'), ('mark-mono-black', 'mono/mark-mono-black.svg', 'mark'),
         ('mark-mono-white', 'mono/mark-mono-white.svg', 'mark'), ('wordmark-light', 'wordmark-light.svg', 'wordmark')]
NUM = r'-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?'


def fmt(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def parse_svg(path):
    s = open(path, encoding='utf-8').read()
    tags = set(re.findall(r'<\s*([A-Za-z][\w:-]*)', s))
    if tags - {'svg', 'path'}:
        sys.exit('druck_pdf: %s: unexpected elements %s' % (path, sorted(tags - {'svg', 'path'})))
    for bad in ('transform', 'stroke', 'opacity', 'fill-rule', 'clip', 'style'):
        if bad in s:
            sys.exit('druck_pdf: %s: unexpected attribute %s' % (path, bad))
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).replace(',', ' ').split()]
    paths = []
    for attrs in re.findall(r'<path\b([^>]*)>', s):
        fill = re.search(r'\bfill="([^"]+)"', attrs).group(1).lower()
        d = re.search(r'\bd="([^"]+)"', attrs).group(1)
        if fill not in CMYK:
            sys.exit('druck_pdf: %s: colour %s has no print value' % (path, fill))
        paths.append((fill, d))
    if not paths:
        sys.exit('druck_pdf: %s: no paths' % path)
    return vb, paths


def path_ops(d):
    """SVG path data (absolute M L H V C Q Z) -> PDF path operators (same coordinates)"""
    toks = re.findall(r'[A-Za-z]|' + NUM, d)
    out, i, cmd = [], 0, None
    cx = cy = sx = sy = 0.0
    nums = lambda n: [float(t) for t in toks[i:i + n]]
    while i < len(toks):
        t = toks[i]
        if re.match(r'[A-Za-z]', t):
            cmd = t; i += 1
            if cmd not in 'MLHVCQZ':
                sys.exit('druck_pdf: path command %s not supported' % cmd)
            if cmd == 'Z':
                out.append('h'); cx, cy = sx, sy; continue
        if cmd == 'M':
            cx, cy = nums(2); sx, sy = cx, cy; out.append('%s %s m' % (fmt(cx), fmt(cy))); i += 2; cmd = 'L'
        elif cmd == 'L':
            cx, cy = nums(2); out.append('%s %s l' % (fmt(cx), fmt(cy))); i += 2
        elif cmd == 'H':
            cx, = nums(1); out.append('%s %s l' % (fmt(cx), fmt(cy))); i += 1
        elif cmd == 'V':
            cy, = nums(1); out.append('%s %s l' % (fmt(cx), fmt(cy))); i += 1
        elif cmd == 'C':
            v = nums(6); out.append(' '.join(fmt(x) for x in v) + ' c'); cx, cy = v[4], v[5]; i += 6
        elif cmd == 'Q':                                   # quadratic -> cubic (exact)
            qx, qy, x, y = nums(4)
            c1 = (cx + 2 / 3 * (qx - cx), cy + 2 / 3 * (qy - cy)); c2 = (x + 2 / 3 * (qx - x), y + 2 / 3 * (qy - y))
            out.append('%s %s %s %s %s %s c' % tuple(fmt(v) for v in (*c1, *c2, x, y))); cx, cy = x, y; i += 4
        else:
            sys.exit('druck_pdf: bad path data near token %d' % i)
    return out


def write_pdf(svg_path, pdf_path, width_mm, title, probe=False):
    vb, paths = parse_svg(svg_path)
    W = width_mm * 72 / 25.4; k = W / vb[2]; H = vb[3] * k
    # SVG user space (y down) -> PDF page (y up): x' = k (x - vx), y' = k (vy + vh - y)
    f8 = lambda v: ('%.9f' % v).rstrip('0').rstrip('.')
    ops = ['q', '%s 0 0 %s %s %s cm' % (f8(k), f8(-k), f8(-vb[0] * k), f8((vb[1] + vb[3]) * k))]
    for fill, d in paths:
        c, m, y, kk = (0, 0, 0, 1) if probe else CMYK[fill]
        ops.append('%s %s %s %s k' % (fmt(c), fmt(m), fmt(y), fmt(kk)))
        ops += path_ops(d); ops.append('f')
    ops.append('Q')
    stream = zlib.compress('\n'.join(ops).encode('ascii'), 9)
    objs = ['<< /Type /Catalog /Pages 2 0 R >>',
            '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
            '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %s %s] /TrimBox [0 0 %s %s] /Resources << >> /Contents 4 0 R >>'
            % (fmt(W), fmt(H), fmt(W), fmt(H)),
            None,
            '<< /Title (%s) >>' % title.replace('\\', '').replace('(', '[').replace(')', ']')]
    buf = bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n'); offs = []
    for n, o in enumerate(objs, 1):
        offs.append(len(buf))
        if o is None:
            buf += b'%d 0 obj\n<< /Length %d /Filter /FlateDecode >>\nstream\n' % (n, len(stream)) + stream + b'\nendstream\nendobj\n'
        else:
            buf += ('%d 0 obj\n%s\nendobj\n' % (n, o)).encode('ascii')
    xref = len(buf)
    buf += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1) + b''.join(b'%010d 00000 n \n' % o for o in offs)
    buf += b'trailer\n<< /Size %d /Root 1 0 R /Info 5 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objs) + 1, xref)
    open(pdf_path, 'wb').write(bytes(buf))
    return vb, W, H


def compare(a_png, b_png):
    """share of ink pixels (of either render) that have no ink of the other render within 1 px: 0 = same geometry,
    the renderers only differ in anti-aliasing along the edges (pdftoppm vs Chromium)"""
    from PIL import Image, ImageChops, ImageFilter
    a = Image.open(a_png).convert('L'); b = Image.open(b_png).convert('L')
    if abs(a.width - b.width) > 1 or abs(a.height - b.height) > 1:
        return 1.0, (a.size, b.size)
    w, h = min(a.width, b.width), min(a.height, b.height)
    ink = lambda im: im.crop((0, 0, w, h)).point(lambda v: 255 if v < 128 else 0)   # ink = 255
    A, B = ink(a), ink(b)
    lone = lambda X, Y: ImageChops.subtract(X, Y.filter(ImageFilter.MaxFilter(3)))  # ink of X with no ink of Y nearby
    bad = sum(1 for v in lone(A, B).tobytes() if v) + sum(1 for v in lone(B, A).tobytes() if v)
    n = sum(1 for v in B.tobytes() if v)
    return bad / max(n, 1), (a.size, b.size)


def main():
    svgdir, outdir, sj, renderjs, tmp = sys.argv[1:6]
    S = json.loads(sj); P = S['print']
    os.makedirs(outdir, exist_ok=True)
    res = []
    for name, src, fam in FILES:
        svg = os.path.join(svgdir, src); mm = P[fam]['print']
        vb, W, H = write_pdf(svg, os.path.join(outdir, name + '.pdf'), mm, 'JAGA Global %s, %d mm' % (name, mm))
        if abs(W / H - vb[2] / vb[3]) > 1e-6:
            sys.exit('druck_pdf: %s: page aspect differs from the viewBox' % name)
        # probe: same geometry, every colour K100, against the SVG with every fill black
        write_pdf(svg, os.path.join(tmp, name + '-probe.pdf'), mm, 'probe', probe=True)
        # reference: the SVG with every fill black and width/height = the viewBox (the rounded height attribute, e.g.
        # 160 x 13.4 for the wordmark, would make Chromium fit the drawing 0.2 % smaller into the box)
        blk = os.path.join(tmp, name + '-black.svg')
        ref = re.sub(r'fill="#[0-9a-fA-F]{3,6}"', 'fill="#000000"', open(svg, encoding='utf-8').read())
        ref = re.sub(r'<svg([^>]*?) width="[^"]+" height="[^"]+"', lambda m: '<svg%s width="%s" height="%s"'
                     % (m.group(1), fmt(vb[2]), fmt(vb[3])), ref, count=1)
        open(blk, 'w', encoding='utf-8').write(ref)
        px = 2400 if vb[2] / vb[3] > 2 else 1200
        subprocess.run(['pdftoppm', '-png', '-singlefile', '-scale-to-x', str(px), '-scale-to-y', '-1',
                        os.path.join(tmp, name + '-probe.pdf'), os.path.join(tmp, name + '-pdf')], check=True)
        subprocess.run(['node', renderjs, blk, os.path.join(tmp, name + '-svg.png'), str(px), 'white', '1'],
                       check=True, capture_output=True)
        bad, sizes = compare(os.path.join(tmp, name + '-pdf.png'), os.path.join(tmp, name + '-svg.png'))
        if bad > 0.0001:
            sys.exit('druck_pdf: %s.pdf differs from %s (%.3f %% of the ink, sizes %s)' % (name, src, 100 * bad, sizes))
        cols = sorted({' '.join(fmt(v) for v in CMYK[f]) for f, _ in parse_svg(svg)[1]})
        res.append('%s.pdf %d mm (%s; = %s, %.3f %%)' % (name, mm, ' + '.join('CMYK ' + c for c in cols), src, 100 * bad))
    print('druck/: %d vector PDFs at the print minimum, pure K: %s' % (len(res), ' | '.join(res)))


if __name__ == '__main__':
    main()
