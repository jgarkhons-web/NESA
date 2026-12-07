"""Geometry core for the JAGA Global mark: centreline bands, rings, boolean union (skia-pathops)."""
import math, re
import pathops
from fontTools.svgLib.path import parse_path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

def f3(v):
    s = f"{v:.3f}".rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

# ---------------------------------------------------------------- primitive outlines (as SVG d strings)
def circle_d(cx, cy, r, cw=True):
    s = 1 if cw else 0
    return (f"M{cx - r} {cy}A{r} {r} 0 1 {s} {cx + r} {cy}A{r} {r} 0 1 {s} {cx - r} {cy}Z")

def ellipse_d(cx, cy, rx, ry, cw=True):
    s = 1 if cw else 0
    return (f"M{cx - rx} {cy}A{rx} {ry} 0 1 {s} {cx + rx} {cy}A{rx} {ry} 0 1 {s} {cx - rx} {cy}Z")

def rect_d(x0, y0, x1, y1):
    return f"M{x0} {y0}L{x1} {y0}L{x1} {y1}L{x0} {y1}Z"

def poly_d(pts):
    return 'M' + 'L'.join(f"{x} {y}" for x, y in pts) + 'Z'

def _cr(pts, start):
    """open Catmull-Rom through pts -> cubic commands (without the initial M unless start)."""
    n = len(pts); d = f"M{pts[0][0]} {pts[0][1]}" if start else f"L{pts[0][0]} {pts[0][1]}"
    for i in range(n - 1):
        p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, n - 1)]
        b1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        b2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{b1[0]} {b1[1]} {b2[0]} {b2[1]} {p2[0]} {p2[1]}"
    return d

def band_d(centre, w, n=96, w_fn=None, hcorr=None):
    """Constant (or variable, w_fn(t)) width band around a parametric centreline centre(t)->(x,y), t in [0,1]; butt ends."""
    pts = [centre(i / n) for i in range(n + 1)]
    L, R = [], []
    eps = 1e-5
    for i, (x, y) in enumerate(pts):
        u = i / n
        a = centre(max(0.0, u - eps)); b = centre(min(1.0, u + eps))
        tx, ty = b[0] - a[0], b[1] - a[1]; tl = math.hypot(tx, ty); tx /= tl; ty /= tl
        nx, ny = -ty, tx
        ww = (w_fn(i / n) if w_fn else w) / 2
        if hcorr: ww *= hcorr + (1 - hcorr) * ty * ty   # horizontal parts thinner (smooth, elliptical-pen stress)
        L.append((x + nx * ww, y + ny * ww)); R.append((x - nx * ww, y - ny * ww))
    R.reverse()
    return _cr(L, True) + _cr(R, False) + 'Z'

# ---------------------------------------------------------------- centrelines
def ellipse_arc(cx, cy, rx, ry, t0, t1, rot=0.0):
    """centreline along ellipse, parametric angle t0..t1 in degrees (0 = 3 o'clock, clockwise on screen); rot in degrees."""
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    def c(u):
        t = math.radians(t0 + (t1 - t0) * u)
        x, y = rx * math.cos(t), ry * math.sin(t)
        return (cx + x * cr - y * sr, cy + x * sr + y * cr)
    return c

def chain(*parts):
    """concatenate centreline functions with relative lengths: parts = [(fn, weight), ...]"""
    tot = sum(w for _, w in parts)
    def c(u):
        acc = 0.0
        for fn, w in parts:
            if u <= (acc + w) / tot or fn is parts[-1][0]:
                return fn(min(1.0, max(0.0, (u * tot - acc) / w)))
            acc += w
    return c

# ---------------------------------------------------------------- boolean ops
def to_path(d):
    p = pathops.Path(); parse_path(d, p.getPen()); return p

def union(ds):
    acc = to_path(ds[0]); acc = pathops.simplify(acc, fix_winding=True)
    for d in ds[1:]:
        acc = pathops.op(acc, to_path(d), pathops.PathOp.UNION, fix_winding=True)
    return acc

def difference(a_ds, b_ds):
    return pathops.op(union(a_ds), union(b_ds), pathops.PathOp.DIFFERENCE, fix_winding=True)

def path_to_d(p, scale=1.0, dx=0.0, dy=0.0):
    pen = SVGPathPen(None, ntos=f3)
    tp = TransformPen(pen, (scale, 0, 0, scale, dx, dy))
    p.draw(tp)
    return pen.getCommands()

def bounds(p):
    return p.bounds  # (xMin, yMin, xMax, yMax)

def centroid(p, steps=24):
    """area centroid of a pathops path (flattened contours, shoelace; holes handled by winding)"""
    A = Cx = Cy = 0.0
    for contour in p.contours:
        pts = []
        cur = None
        for verb, args in contour.segments:
            if verb == 'moveTo': cur = args[0]; pts.append(cur)
            elif verb == 'lineTo': cur = args[0]; pts.append(cur)
            elif verb == 'curveTo':
                p0 = cur; p1, p2, p3 = args
                for i in range(1, steps + 1):
                    t = i / steps; mt = 1 - t
                    pts.append((mt**3*p0[0] + 3*mt*mt*t*p1[0] + 3*mt*t*t*p2[0] + t**3*p3[0],
                                mt**3*p0[1] + 3*mt*mt*t*p1[1] + 3*mt*t*t*p2[1] + t**3*p3[1]))
                cur = p3
            elif verb == 'qCurveTo':
                p0 = cur; p1, p2 = args[-2], args[-1]
                for i in range(1, steps + 1):
                    t = i / steps; mt = 1 - t
                    pts.append((mt*mt*p0[0] + 2*mt*t*p1[0] + t*t*p2[0], mt*mt*p0[1] + 2*mt*t*p1[1] + t*t*p2[1]))
                cur = p2
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            c = x0 * y1 - x1 * y0
            A += c; Cx += (x0 + x1) * c; Cy += (y0 + y1) * c
    A /= 2
    return Cx / (6 * A), Cy / (6 * A), abs(A)
