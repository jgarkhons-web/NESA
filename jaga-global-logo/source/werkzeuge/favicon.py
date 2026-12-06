#!/usr/bin/env python3
"""favicon.py <app-icon.svg> <outdir>  -> favicon.ico (16/32/48), favicon-16.png, favicon-32.png, apple-touch-icon.png (180),
android-chrome-192.png, android-chrome-512.png, site.webmanifest. Needs node render.js next to this file."""
import sys, os, subprocess, json
from PIL import Image
svg, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__))
def render(size, path):
    subprocess.run(['node', os.path.join(here, 'render.js'), svg, path, str(size), 'transparent', '1'], check=True, capture_output=True)
    im = Image.open(path).convert('RGBA')
    if im.size != (size, size): im = im.resize((size, size), Image.LANCZOS); im.save(path)
    return im
sizes = {16: 'favicon-16.png', 32: 'favicon-32.png', 48: 'favicon-48.png', 180: 'apple-touch-icon.png', 192: 'android-chrome-192.png', 512: 'android-chrome-512.png'}
ims = {s: render(s, os.path.join(out, n)) for s, n in sizes.items()}
ims[48].save(os.path.join(out, 'favicon.ico'), format='ICO', append_images=[ims[32], ims[16]], sizes=[(48, 48), (32, 32), (16, 16)])
os.remove(os.path.join(out, 'favicon-48.png'))
json.dump({"name": "JAGA Global", "short_name": "JAGA", "icons": [
    {"src": "android-chrome-192.png", "sizes": "192x192", "type": "image/png"},
    {"src": "android-chrome-512.png", "sizes": "512x512", "type": "image/png"}],
    "theme_color": "#060606", "background_color": "#060606", "display": "standalone"}, open(os.path.join(out, 'site.webmanifest'), 'w'), indent=2)
ico = Image.open(os.path.join(out, 'favicon.ico')); print('favicon.ico sizes:', getattr(ico, 'ico', None) and ico.ico.sizes())
print('wrote', sorted(os.listdir(out)))
