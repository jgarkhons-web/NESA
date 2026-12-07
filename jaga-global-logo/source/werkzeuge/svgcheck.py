#!/usr/bin/env python3
"""Lint a logo SVG for portability. svgcheck.py file.svg [more.svg ...]  -> JSON per file; exit 1 if any 'errors'.
errors: no viewBox, <text>/<tspan>, <script>, <image>, <foreignObject>, external href, <use>, <filter>, <mask>, <style>, missing xmlns
warnings: stroke attributes present (final masters must be fill-only), gradients, transforms, >60 KB,
          root <svg> without width/height (an <img> without CSS size then stretches to the container width: huge or
          unpredictable logos in mail signatures, CMS editors, Office, Markdown)
"""
import sys, json, re
import xml.etree.ElementTree as ET
rc = 0
for fn in sys.argv[1:]:
    rep = {'file': fn, 'errors': [], 'warnings': []}
    try:
        raw = open(fn, encoding='utf-8').read()
        root = ET.fromstring(raw)
    except Exception as e:
        rep['errors'].append(f'parse: {e}'); print(json.dumps(rep)); rc = 1; continue
    tag = lambda el: el.tag.split('}')[-1]
    if tag(root) != 'svg': rep['errors'].append('root is not <svg>')
    if 'xmlns="http://www.w3.org/2000/svg"' not in raw: rep['errors'].append('missing xmlns')
    vb = root.get('viewBox')
    if not vb: rep['errors'].append('missing viewBox')
    rw, rh = root.get('width'), root.get('height')
    rep['size'] = [rw or '-', rh or '-']
    if not (rw and rh): rep['warnings'].append('root <svg> has no width/height (natural size undefined in <img>, mail, CMS, Office)')
    else:
        try:
            x, y, w, h = [float(v) for v in vb.replace(',', ' ').split()]
            rep['viewBox'] = [x, y, w, h]; rep['aspect'] = round(w/h, 4)
        except Exception: rep['errors'].append('bad viewBox')
    tags = {}
    fills = set(); strokes = 0; transforms = 0
    for el in root.iter():
        t = tag(el); tags[t] = tags.get(t, 0) + 1
        if t in ('text', 'tspan', 'script', 'image', 'foreignObject', 'use', 'filter', 'mask', 'style', 'clipPath'):
            rep['errors'].append(f'<{t}> not allowed')
        for k, v in el.attrib.items():
            kk = k.split('}')[-1]
            if kk == 'href' and not v.startswith('#'): rep['errors'].append(f'external href {v}')
            if kk == 'fill' and v != 'none': fills.add(v)
            if kk.startswith('stroke') and v != 'none': strokes += 1
            if kk == 'transform': transforms += 1
            if kk == 'style':
                if 'stroke' in v and 'stroke:none' not in v.replace(' ', ''): strokes += 1
                m = re.search(r'fill:\s*([^;]+)', v)
                if m and m.group(1).strip() != 'none': fills.add(m.group(1).strip())
    rep['tags'] = tags; rep['fills'] = sorted(fills); rep['stroke_attrs'] = strokes; rep['transforms'] = transforms
    rep['bytes'] = len(raw.encode())
    if strokes: rep['warnings'].append(f'{strokes} stroke attribute(s): final masters must be fill-only')
    if tags.get('linearGradient') or tags.get('radialGradient'): rep['warnings'].append('gradient present (ok only for the silver variant)')
    if transforms: rep['warnings'].append(f'{transforms} transform attribute(s) (allowed, but prefer baked coordinates)')
    if rep['bytes'] > 60000: rep['warnings'].append('file > 60 KB')
    if rep['errors']: rc = 1
    print(json.dumps(rep))
sys.exit(rc)
