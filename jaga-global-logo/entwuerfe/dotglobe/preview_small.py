#!/usr/bin/env python3
"""Supplementary small-size proof (not part of sheet.js): renders mark.svg and mark-small.svg at real pixel sizes,
upscales with nearest-neighbour and composes small-sizes.png. Run after build.py."""
import os, subprocess, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); T = 'source/werkzeuge'
os.makedirs(os.path.join(HERE, 'iter'), exist_ok=True)
def render(svg, size, bg):
    out = os.path.join(HERE, 'iter', f'pv-{os.path.basename(svg)[:-4]}-{size}-{bg.strip("#")}.png')
    subprocess.run(['node', os.path.join(T, 'render.js'), os.path.join(HERE, svg), out, str(size), bg, '1'], check=True, capture_output=True)
    return Image.open(out).convert('RGBA')
rows = [('mark.svg', [96, 64, 48, 32, 16], 'mark.svg (Hauptmarke)'),
        ('mark-small.svg', [48, 32, 24, 20, 16], 'mark-small.svg (<= 40 px)'),
        ('app-icon.svg', [64, 48, 32, 24, 16], 'app-icon.svg (Favicon-Kachel)')]
ZOOM = 4; STEP = 215
canvas = Image.new('RGBA', (2 * (5 * STEP + 60) + 30, len(rows) * (96 * ZOOM // 2 + 60) + 20), (26, 26, 26, 255))
d = ImageDraw.Draw(canvas)
y = 10
for svg, sizes, label in rows:
    for bi, bg in enumerate(('#060606', 'white')):
        x = 10 + bi * (5 * STEP + 70)
        panel_h = 96 * ZOOM // 2 + 40
        d.rectangle([x, y, x + 5 * STEP + 50, y + panel_h], fill=((26, 26, 26, 255) if svg == 'app-icon.svg' else (6, 6, 6, 255)) if bg != 'white' else (255, 255, 255, 255))
        d.text((x + 8, y + panel_h - 14), f'{label}  @ {", ".join(map(str, sizes))} px, {ZOOM//2}x nearest', fill=(136, 136, 136, 255))
        cx = x + 20
        for sz in sizes:
            im = render(svg if not (svg != 'app-icon.svg' and bg == 'white') else svg.replace('.svg', '-light.svg'), sz, bg)
            im2 = im.resize((im.width * ZOOM // 2, im.height * ZOOM // 2), Image.NEAREST)
            canvas.paste(im2, (cx, y + 12), im2); cx += STEP
    y += panel_h + 20
canvas.save(os.path.join(HERE, 'small-sizes.png')); print('wrote small-sizes.png')
