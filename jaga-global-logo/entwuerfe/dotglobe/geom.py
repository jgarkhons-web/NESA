"""Dot-globe geometry: orthographic projection of a lat/lon graticule on a sphere.
Each graticule node is a small disc lying ON the sphere; its orthographic image is an ellipse whose
radial axis (toward the picture centre) is foreshortened. All output is fill-only path data."""
import math

def f(v):
    s = f"{v:.3f}".rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

def project(lat, lon, tilt=0.0, roll=0.0):
    """Unit-sphere point -> (x, y_svg_down, depth) after tipping the north pole toward the viewer by `tilt`
    degrees and rotating the picture clockwise by `roll` degrees. depth = cos of the angle to the view axis."""
    la, lo = math.radians(lat), math.radians(lon)
    X = math.cos(la) * math.sin(lo); Y = math.sin(la); Z = math.cos(la) * math.cos(lo)
    T = math.radians(tilt)
    Y2 = Y * math.cos(T) - Z * math.sin(T); Z2 = Y * math.sin(T) + Z * math.cos(T)
    Rl = math.radians(roll)
    x = X * math.cos(Rl) + Y2 * math.sin(Rl); y = -X * math.sin(Rl) + Y2 * math.cos(Rl)
    return x, -y, Z2

def graticule(rows, tilt=0.0, roll=0.0, depth_min=0.0):
    """rows: list of (lat, lon_step, lon_offset). lat=+-90 gives a single pole node.
    Returns list of (x, y, depth, lat, lon) for nodes facing the viewer (depth >= depth_min)."""
    out = []
    for lat, step, off in rows:
        lons = [0.0] if abs(lat) >= 90 else [off + k * step for k in range(int(round(360 / step)))]
        for lon in lons:
            lon = ((lon + 180) % 360) - 180
            x, y, d = project(lat, lon, tilt, roll)
            if d < depth_min - 1e-9: continue
            out.append((x, y, d, lat, lon))
    return out

def ellipse_path(cx, cy, a_t, a_r, ang_deg):
    """Ellipse centred (cx,cy): semi-axis a_t along direction ang_deg, semi-axis a_r perpendicular (baked, no transform)."""
    if abs(a_t - a_r) < 1e-6:
        r = a_t
        return f"M{f(cx-r)} {f(cy)}a{f(r)} {f(r)} 0 1 0 {f(2*r)} 0a{f(r)} {f(r)} 0 1 0 {f(-2*r)} 0Z"
    rad = math.radians(ang_deg)
    dx, dy = math.cos(rad) * a_t, math.sin(rad) * a_t
    p0 = (cx + dx, cy + dy); p1 = (cx - dx, cy - dy)
    return (f"M{f(p0[0])} {f(p0[1])}A{f(a_t)} {f(a_r)} {f(ang_deg)} 1 0 {f(p1[0])} {f(p1[1])}"
            f"A{f(a_t)} {f(a_r)} {f(ang_deg)} 1 0 {f(p0[0])} {f(p0[1])}Z")

def dots(nodes, R=100, d0=0.16, shrink=0.0, rmin=1.0, cx0=0.0, cy0=0.0, gamma=1.0):
    """nodes -> list of dicts {d, cx, cy, at, ar, depth}.
    d0: tangential diameter of a centre-facing dot as a fraction of R.
    shrink: overall diameter reduction toward the limb  D = d0*R*(1 - shrink*(1-depth^gamma)).
    rmin: radial/tangential axis ratio at the limb       ratio = rmin + (1-rmin)*depth."""
    out = []
    for (ux, uy, dep, lat, lon) in nodes:
        cx, cy = cx0 + ux * R, cy0 + uy * R
        D = d0 * R * (1 - shrink * (1 - dep ** gamma))
        ratio = rmin + (1 - rmin) * dep
        a_t = D / 2; a_r = D / 2 * ratio
        rx, ry = cx - cx0, cy - cy0
        if math.hypot(rx, ry) < 1e-9:
            ang = 0.0; a_r = a_t
        else:
            ang = math.degrees(math.atan2(ry, rx)) + 90   # tangential direction
        out.append(dict(d=ellipse_path(cx, cy, a_t, a_r, ang), cx=cx, cy=cy, at=a_t, ar=a_r, depth=dep, lat=lat, lon=lon, ang=ang))
    return out

def bbox(dlist):
    xs = []; ys = []
    for e in dlist:
        # exact bbox of a rotated ellipse
        t = math.radians(e['ang']); a, b = e['at'], e['ar']
        hx = math.sqrt((a * math.cos(t)) ** 2 + (b * math.sin(t)) ** 2)
        hy = math.sqrt((a * math.sin(t)) ** 2 + (b * math.cos(t)) ** 2)
        xs += [e['cx'] - hx, e['cx'] + hx]; ys += [e['cy'] - hy, e['cy'] + hy]
    return min(xs), min(ys), max(xs), max(ys)

def min_gap(dlist):
    """Smallest edge-to-edge gap between any two dots (approx. using the larger semi-axis of each, i.e. conservative)."""
    best = (1e9, None)
    for i in range(len(dlist)):
        for j in range(i + 1, len(dlist)):
            a, b = dlist[i], dlist[j]
            dist = math.hypot(a['cx'] - b['cx'], a['cy'] - b['cy'])
            # project each ellipse's extent along the connecting direction
            ang = math.atan2(b['cy'] - a['cy'], b['cx'] - a['cx'])
            def ext(e):
                t = ang - math.radians(e['ang'])
                return math.sqrt((e['at'] * math.cos(t)) ** 2 + (e['ar'] * math.sin(t)) ** 2)
            g = dist - ext(a) - ext(b)
            if g < best[0]: best = (g, (a['lat'], a['lon'], b['lat'], b['lon']))
    return best

def rows_standard(step=30, pole_step=60, pole_lat=60, stagger=False):
    rows = [(90, 0, 0)]
    for lat in range(90 - step, -90, -step):
        st = pole_step if abs(lat) >= pole_lat else step
        off = (st / 2 if (stagger and ((lat // step) % 2)) else 0)
        rows.append((lat, st, off))
    rows.append((-90, 0, 0))
    return rows
