#!/usr/bin/env python3
"""Fill-only SVG path helpers for logo marks (no strokes). Every function returns an SVG path 'd' string.
Rings/bands use opposite winding for inner/outer contours, so they work with nonzero AND evenodd fill rules.
Coordinates are SVG (y down). Angles in degrees, 0 = 3 o'clock, increasing CLOCKWISE on screen.

CLI (prints the d string):
  shapes.py disc CX CY R
  shapes.py ring CX CY R W                 # circular ring: centreline radius R, thickness W
  shapes.py ellipse_ring CX CY RX RY W     # exact parallel offset of an ellipse (smooth cubic curves)
  shapes.py arc CX CY R W A0 A1 [round|butt]   # band along a circle from angle A0 to A1 (|A1-A0| < 360)
  shapes.py seg X1 Y1 X2 Y2 W [round|butt]     # straight stroke segment as a filled shape
  shapes.py bar X Y W H [RX]               # (rounded) rectangle
Import:  sys.path.insert(0,'<pfad>/source/werkzeuge'); from shapes import *
"""
import math, sys

def _f(v):
    s = f"{v:.3f}".rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

def _ell(cx, cy, rx, ry, sweep):
    return (f"M{_f(cx-rx)} {_f(cy)}a{_f(rx)} {_f(ry)} 0 1 {sweep} {_f(2*rx)} 0"
            f"a{_f(rx)} {_f(ry)} 0 1 {sweep} {_f(-2*rx)} 0Z")

def disc(cx, cy, r, sweep=0):
    return _ell(cx, cy, r, r, sweep)

def ellipse(cx, cy, rx, ry, sweep=0):
    return _ell(cx, cy, rx, ry, sweep)

def ring(cx, cy, r, w):
    return disc(cx, cy, r + w/2, 0) + disc(cx, cy, r - w/2, 1)

def _smooth_closed(pts):
    """Closed Catmull-Rom spline through pts -> cubic bezier path."""
    n = len(pts)
    d = f"M{_f(pts[0][0])} {_f(pts[0][1])}"
    for i in range(n):
        p0 = pts[(i-1) % n]; p1 = pts[i]; p2 = pts[(i+1) % n]; p3 = pts[(i+2) % n]
        b1 = (p1[0] + (p2[0]-p0[0])/6, p1[1] + (p2[1]-p0[1])/6)
        b2 = (p2[0] - (p3[0]-p1[0])/6, p2[1] - (p3[1]-p1[1])/6)
        d += f"C{_f(b1[0])} {_f(b1[1])} {_f(b2[0])} {_f(b2[1])} {_f(p2[0])} {_f(p2[1])}"
    return d + "Z"

def ellipse_ring(cx, cy, rx, ry, w, n=72):
    """Exact parallel-offset ring around an ellipse (constant thickness w)."""
    outer = []; inner = []
    for i in range(n):
        t = 2*math.pi*i/n
        x = rx*math.cos(t); y = ry*math.sin(t)
        nx = x/(rx*rx); ny = y/(ry*ry); nl = math.hypot(nx, ny); nx /= nl; ny /= nl
        outer.append((cx+x+nx*w/2, cy+y+ny*w/2)); inner.append((cx+x-nx*w/2, cy+y-ny*w/2))
    inner.reverse()
    return _smooth_closed(outer) + _smooth_closed(inner)

def arc(cx, cy, r, w, a0, a1, cap='round'):
    """Band along circle radius r (centreline), thickness w, from angle a0 to a1 (deg, clockwise positive)."""
    if abs(a1-a0) >= 360: raise ValueError('use ring() for full circles')
    ro = r + w/2; ri = r - w/2
    A0 = math.radians(a0); A1 = math.radians(a1)
    sweep = 1 if a1 > a0 else 0
    large = 1 if abs(a1-a0) > 180 else 0
    P = lambda rad, ang: (cx + rad*math.cos(ang), cy + rad*math.sin(ang))
    o0 = P(ro, A0); o1 = P(ro, A1); i0 = P(ri, A0); i1 = P(ri, A1)
    d = f"M{_f(o0[0])} {_f(o0[1])}A{_f(ro)} {_f(ro)} 0 {large} {sweep} {_f(o1[0])} {_f(o1[1])}"
    if cap == 'round': d += f"A{_f(w/2)} {_f(w/2)} 0 0 {sweep} {_f(i1[0])} {_f(i1[1])}"
    else: d += f"L{_f(i1[0])} {_f(i1[1])}"
    d += f"A{_f(ri)} {_f(ri)} 0 {large} {1-sweep} {_f(i0[0])} {_f(i0[1])}"
    if cap == 'round': d += f"A{_f(w/2)} {_f(w/2)} 0 0 {sweep} {_f(o0[0])} {_f(o0[1])}"
    return d + "Z"

def seg(x1, y1, x2, y2, w, cap='round'):
    """Straight stroke from (x1,y1) to (x2,y2) with width w as a filled shape."""
    dx = x2-x1; dy = y2-y1; L = math.hypot(dx, dy)
    if L == 0: return disc(x1, y1, w/2) if cap == 'round' else ''
    nx = -dy/L*w/2; ny = dx/L*w/2
    a = (x1+nx, y1+ny); b = (x2+nx, y2+ny); c = (x2-nx, y2-ny); e = (x1-nx, y1-ny)
    d = f"M{_f(a[0])} {_f(a[1])}L{_f(b[0])} {_f(b[1])}"
    if cap == 'round': d += f"A{_f(w/2)} {_f(w/2)} 0 0 1 {_f(c[0])} {_f(c[1])}"
    else: d += f"L{_f(c[0])} {_f(c[1])}"
    d += f"L{_f(e[0])} {_f(e[1])}"
    if cap == 'round': d += f"A{_f(w/2)} {_f(w/2)} 0 0 1 {_f(a[0])} {_f(a[1])}"
    return d + "Z"

def bar(x, y, w, h, rx=0):
    rx = min(rx, w/2, h/2)
    if rx <= 0: return f"M{_f(x)} {_f(y)}h{_f(w)}v{_f(h)}h{_f(-w)}Z"
    return (f"M{_f(x+rx)} {_f(y)}h{_f(w-2*rx)}a{_f(rx)} {_f(rx)} 0 0 1 {_f(rx)} {_f(rx)}v{_f(h-2*rx)}"
            f"a{_f(rx)} {_f(rx)} 0 0 1 {_f(-rx)} {_f(rx)}h{_f(-(w-2*rx))}a{_f(rx)} {_f(rx)} 0 0 1 {_f(-rx)} {_f(-rx)}"
            f"v{_f(-(h-2*rx))}a{_f(rx)} {_f(rx)} 0 0 1 {_f(rx)} {_f(-rx)}Z")

def pill(x, y, w, h):
    return bar(x, y, w, h, min(w, h)/2)

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    cmd, args = a[0], a[1:]
    cap = None
    if args and args[-1] in ('round', 'butt'): cap = args.pop()
    nums = [float(v) for v in args]
    fn = {'disc': disc, 'ring': ring, 'ellipse_ring': ellipse_ring, 'arc': arc, 'seg': seg, 'bar': bar, 'pill': pill}[cmd]
    print(fn(*nums, **({'cap': cap} if cap and cmd in ('arc', 'seg') else {})))
