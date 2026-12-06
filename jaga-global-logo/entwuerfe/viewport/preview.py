#!/usr/bin/env python3
"""Render a variant folder: mark @64x4, @32x1, @16x1 (dark + light), app icon, lockup; compose a zoomed review PNG.
usage: python3 -I preview.py DIR  -> DIR/review.png"""
import os, subprocess, sys
from PIL import Image, ImageDraw
TOOLS = 'source/werkzeuge'
d = sys.argv[1]
def render(svg, png, w, bg, sc):
    subprocess.run(['node', f'{TOOLS}/render.js', svg, png, str(w), bg, str(sc)], check=True, capture_output=True)
jobs = [('mark.svg', 'm64d', 64, '#060606', 4), ('mark.svg', 'm32d', 32, '#060606', 1), ('mark.svg', 'm16d', 16, '#060606', 1),
        ('mark-light.svg', 'm64l', 64, 'white', 4), ('mark-light.svg', 'm32l', 32, 'white', 1), ('mark-light.svg', 'm16l', 16, 'white', 1),
        ('app-icon.svg', 'app', 64, '#1a1a1a', 4), ('app-icon.svg', 'app32', 32, '#1a1a1a', 1), ('app-icon.svg', 'app16', 16, '#1a1a1a', 1),
        ('logo-dark.svg', 'ld', 900, '#060606', 1), ('logo-light.svg', 'll', 900, 'white', 1)]
imgs = {}
for svg, key, w, bg, sc in jobs:
    p = f'{d}/{svg}'
    if not os.path.exists(p): continue
    out = f'{d}/_{key}.png'; render(p, out, w, bg, sc); imgs[key] = Image.open(out).convert('RGB')
W = 1400; H = 980
sheet = Image.new('RGB', (W, H), '#1a1a1a'); dr = ImageDraw.Draw(sheet)
def put(key, x, y, zoom=1, label=''):
    if key not in imgs: return
    im = imgs[key]
    if zoom != 1: im = im.resize((im.width*zoom, im.height*zoom), Image.NEAREST)
    sheet.paste(im, (x, y)); dr.text((x, y + im.height + 4), label, fill='#888')
put('m64d', 20, 20, 1, 'mark 64px @4x (dark)'); put('m64l', 300, 20, 1, 'mark 64px @4x (light)')
put('m32d', 580, 20, 8, '32px x8'); put('m32l', 850, 20, 8, '32px x8')
put('m16d', 580, 300, 16, '16px x16'); put('m16l', 850, 300, 16, '16px x16')
put('app', 20, 300, 1, 'app icon 64 @4x'); put('app32', 300, 300, 8, 'app 32 x8'); put('app16', 300, 580, 8, 'app 16 x8')
put('m32d', 1120, 20, 1, '32 actual'); put('m16d', 1180, 20, 1, '16'); put('m32l', 1120, 80, 1, ''); put('m16l', 1180, 80, 1, '')
put('ld', 20, 640, 1, 'logo-dark 900px'); put('ll', 20, 800, 1, 'logo-light 900px')
sheet.save(f'{d}/review.png'); print('wrote', f'{d}/review.png')
