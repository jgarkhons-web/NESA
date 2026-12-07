# zoom.py out.png factor img1 img2 ... : nearest-neighbour zoom with a 1px grid
import sys
from PIL import Image, ImageDraw
out, f = sys.argv[1], int(sys.argv[2]); ims = [Image.open(p).convert('RGB') for p in sys.argv[3:]]
zs = []
for im in ims:
    z = im.resize((im.width * f, im.height * f), Image.NEAREST); d = ImageDraw.Draw(z)
    for i in range(0, z.width, f): d.line([(i, 0), (i, z.height)], fill=(70, 70, 70))
    for j in range(0, z.height, f): d.line([(0, j), (z.width, j)], fill=(70, 70, 70))
    zs.append(z)
W = sum(z.width + 16 for z in zs); H = max(z.height for z in zs)
B = Image.new('RGB', (W, H), (128, 128, 128)); x = 0
for z in zs: B.paste(z, (x, 0)); x += z.width + 16
B.save(out); print(out, B.size)
