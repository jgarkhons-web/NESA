#!/usr/bin/env python3
"""druckmass.py  -> print minimum sizes, derived from the smallest gap of every master file (README "Mindestgrößen").

Method (exact vector geometry, skia-pathops): ink spread in print is a dilation of every filled shape by s. A gap
"closes" at the first s where the topology of the artwork changes: two ink parts merge (fewer outer contours), a white
area is cut in two (more holes) or a counter fills up (fewer holes). The smallest gap of a file is 2 x that s. Measured
per element (mark, JAGA, GLOBAL, sub line) and for the whole file. Then:
    smallest print size = required gap in mm / (smallest gap / artwork width)
Required gap: offset and digital print 0.3 mm (0.25 mm is the limit, 0.3 leaves a reserve for paper and toner),
rubber stamp 0.4 mm (stamp ink spreads more), cut vinyl / sign 1.0 mm (weeding).
Prints a table (mm) and, with --json, the numbers as JSON.

    ../../venv/bin/python druckmass.py [--json]
"""
import sys, os, re, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pathops                                    # noqa: E402
import geom                                       # noqa: E402

GAP_MM = dict(print=0.30, stamp=0.40, vinyl=1.00)
MARK_D = 320.0                                    # mark diameter in master units (every lockup uses the same mark)


def paths(svgfile):
    s = open(os.path.join(HERE, svgfile), encoding='utf-8').read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
    ds = re.findall(r'<path[^>]*d="([^"]+)"', s)
    return vb, [geom.to_path(d) for d in ds]


def union(ps):
    acc = pathops.Path()
    for p in ps:
        acc = pathops.op(acc, p, pathops.PathOp.UNION, fix_winding=True)
    return acc


def topo(p, s):
    """(outer contours, holes) of p dilated by s; tiny numeric slivers ignored"""
    q = pathops.Path(); p.draw(q.getPen())
    if s > 0:
        st = pathops.Path(); p.draw(st.getPen())
        st.stroke(2 * s, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
        st.convertConicsToQuads()
        q = pathops.op(q, st, pathops.PathOp.UNION, fix_winding=True)
    q = pathops.simplify(q, fix_winding=True)
    cs = [c for c in q.contours if abs(c.area) >= 1.0]            # numeric slivers of the stroke (< 1 unit^2) ignored
    big = max(cs, key=lambda c: (c.bounds[2] - c.bounds[0]) * (c.bounds[3] - c.bounds[1]))
    outer = sum(1 for c in cs if c.clockwise == big.clockwise)    # the largest contour is an outer one
    return outer, len(cs) - outer


def smallest_gap(p, hi, step=0.25):
    """2 x the smallest dilation that changes the topology. Scan in steps of 0.25 units (a change can be undone by a
    later one, e.g. a hole that appears and then fills up), then bisect the first change to 0.01 units."""
    lo = 0.5
    t0 = topo(p, lo)
    s = lo
    while s < hi:
        if topo(p, s + step) != t0: break
        s += step
    else:
        return None, t0
    a, b = s, s + step
    while b - a > 0.01:
        mid = (a + b) / 2
        if topo(p, mid) == t0: a = mid
        else: b = mid
    return 2 * b, t0


def measure(svgfile, groups):
    """groups: names of the <path> elements in file order (e.g. mark, JAGA, GLOBAL); returns per group + whole file"""
    vb, ps = paths(svgfile)
    res = {}
    for name, p in zip(groups, ps):
        res[name] = smallest_gap(p, 40)[0]
    res['_all'] = smallest_gap(union(ps), 40)[0]
    return vb, res


FILES = [   # file, element names, how the mark diameter relates to the width
    ('mark-light.svg', ['Marke']),
    ('logo-light.svg', ['Marke', 'JAGA', 'GLOBAL']),
    ('stacked-light.svg', ['Marke', 'JAGA', 'GLOBAL', 'Unterzeile']),
    ('wordmark-light.svg', ['JAGA', 'GLOBAL']),
]


def run():
    out = {}
    for f, groups in FILES:
        vb, r = measure(f, groups)
        W = vb[2]
        g = r['_all']
        e = dict(width_units=W, gap_units=g, gap_per_width=g / W, elements={k: v for k, v in r.items() if k != '_all'},
                 min_width_mm={k: round(mm / (g / W), 2) for k, mm in GAP_MM.items()})
        if 'Marke' in groups:
            e['D_per_width'] = MARK_D / W
            e['min_D_mm'] = {k: round(v * MARK_D / W, 2) for k, v in e['min_width_mm'].items()}
        out[f] = e
    return out


def main():
    out = run()
    if '--json' in sys.argv:
        print(json.dumps(out)); return
    print('smallest gap per element (units of the file; mark diameter D = 320 units):')
    for f, e in out.items():
        els = ', '.join('%s %.1f%s' % (k, v, ' (= %.4f D)' % (v / MARK_D) if k == 'Marke' else '') for k, v in e['elements'].items() if v)
        print('  %-20s %s | whole file %.1f = %.5f x width' % (f, els, e['gap_units'], e['gap_per_width']))
    print('smallest width in print (mm) for a gap of ' + ' / '.join('%.2f mm (%s)' % (v, k) for k, v in GAP_MM.items()) + ':')
    for f, e in out.items():
        print('  %-20s width %s%s' % (f, ' / '.join('%.1f' % v for v in e['min_width_mm'].values()),
              ('  -> D ' + ' / '.join('%.2f' % v for v in e['min_D_mm'].values())) if 'min_D_mm' in e else ''))


if __name__ == '__main__':
    main()
