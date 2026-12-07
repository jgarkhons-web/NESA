#!/usr/bin/env python3
"""favicon.py <app-icon-square.svg> <outdir> [favicon-16.svg favicon-32.svg [favicon-48.svg [favicon-24.svg]]]
-> favicon.ico (16/24/32/48), favicon-16.png, favicon-32.png, apple-touch-icon.png (180), android-chrome-192.png,
   android-chrome-512.png, site.webmanifest. Needs node render.js next to this file.
Every ICO entry is rendered 1:1 (scale 1) from its own pixel-hinted cut: 16 from favicon-16.svg, 24 from favicon-24.svg,
32 from favicon-32.svg, 48 from favicon-48.svg (Windows uses 48 for shortcuts and tiles). A size without its own cut
falls back to the next larger cut (old behaviour: 48 from the 32 cut = edges on half pixels) and says so.
The large icons come from the first file (full-bleed, no built-in corner radius: iOS and Android round the corners
themselves). Without any cut every size is rendered from the first file."""
import sys, os, subprocess, json
from PIL import Image
svg, out = sys.argv[1], sys.argv[2]
cuts = {16: sys.argv[3] if len(sys.argv) > 3 else None, 32: sys.argv[4] if len(sys.argv) > 4 else None,
        48: sys.argv[5] if len(sys.argv) > 5 else None, 24: sys.argv[6] if len(sys.argv) > 6 else None}
os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__))
def render(src, size, path):
    subprocess.run(['node', os.path.join(here, 'render.js'), src, path, str(size), 'transparent', '1'], check=True, capture_output=True)
    im = Image.open(path).convert('RGBA')
    if im.size != (size, size): im = im.resize((size, size), Image.LANCZOS); im.save(path)
    return im
def cut_for(n):
    if cuts.get(n): return cuts[n]
    for m in sorted(k for k in cuts if k > n and cuts[k]):
        print(f'WARN: no {n} px cut - {n} px rendered from the {m} px cut (not hinted)'); return cuts[m]
    for m in sorted((k for k in cuts if cuts[k]), reverse=True):
        print(f'WARN: no {n} px cut - rendered from the {m} px cut (not hinted)'); return cuts[m]
    return svg
ico_sizes = [48, 32, 24, 16]
ims = {n: render(cut_for(n), n, os.path.join(out, f'favicon-{n}.png')) for n in ico_sizes}
for n, src, name in ((180, svg, 'apple-touch-icon.png'), (192, svg, 'android-chrome-192.png'), (512, svg, 'android-chrome-512.png')):
    render(src, n, os.path.join(out, name))
ims[48].save(os.path.join(out, 'favicon.ico'), format='ICO', sizes=[(n, n) for n in ico_sizes],
             append_images=[ims[n] for n in ico_sizes[1:]])
for n in (24, 48): os.remove(os.path.join(out, f'favicon-{n}.png'))
json.dump({"name": "JAGA Global", "short_name": "JAGA", "icons": [
    {"src": "android-chrome-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
    {"src": "android-chrome-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}],
    "theme_color": "#060606", "background_color": "#060606", "display": "standalone"}, open(os.path.join(out, 'site.webmanifest'), 'w'), indent=2)
ico = Image.open(os.path.join(out, 'favicon.ico'))
print('favicon.ico sizes:', sorted(ico.ico.sizes()))
# every ICO entry must be the 1:1 render of its own cut (no resampling)
for n in ico_sizes:
    ico.size = (n, n); e = ico.convert('RGBA')
    assert e.tobytes() == ims[n].tobytes(), f'ICO entry {n} differs from its render'
print('ICO entries identical to their 1:1 renders: ok')
print('wrote', sorted(os.listdir(out)))
