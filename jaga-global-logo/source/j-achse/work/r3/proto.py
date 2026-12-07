import sys, math, json
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..'))
import geom, jmark
from geom import path_to_d
HC = 0.875
def P(**kw):
    p = dict(cx=32, cy=32, R=32, ring=7.8, pole=7.8*HC, line=7.8, wb=7.8*HC, stem_r=40.9, stem_top=3.0,
             bowl_w=24.6, bowl_y=39.8, lead=1.0, bowl_bottom=50.0, k_out=0.615, k_in=0.645, term_y=39.8,
             eq_cx=32, eq_cy=25.1, eq_rx=25, eq_ry=6.5, eq_t=7.8*HC, eq_gap=7.0, right_stub=True)
    p.update(kw); return p
def report(p, name):
    r, q = jmark.clearances(p)
    ji = q['ji']
    print('==', name)
    for k, v in r.items():
        print('  %-44s %6.2f grid = %6.1f master %s' % (k, v[0], v[0]*5, '' if v[1] is None else '(%.1f,%.1f)'%(96+5*v[1][0],96+5*v[1][1])))
    # J proportions
    inner_top_at_stem = 32 - (32-p['pole'])*math.sqrt(1-((ji['sl']+ji['sr'])/2-32)**2/(32-p['ring'])**2)
    w = ji['sr']-ji['hl']; h = ji['bot']-inner_top_at_stem
    print('  J width %.1f master, visible height %.1f master, ratio %.3f; hook outer x %.1f' % (w*5, h*5, w/h, 96+5*ji['hl']))
    # equator sagitta of the visible left arm
    xi = 32 - (32 - p['ring'])  # ring inner at y~eq
    x0 = 32-(32-p['ring']); x1 = ji['sl']-p['eq_gap']
    f = lambda x: jmark.eq_centre_y(p, x)
    # sagitta: max distance of curve from chord
    y0, y1 = f(x0), f(x1)
    best = 0
    for i in range(201):
        x = x0 + (x1-x0)*i/200; y = f(x)
        yc = y0 + (y1-y0)*(x-x0)/(x1-x0)
        best = max(best, y-yc)
    ang = math.degrees(math.atan2(y1-y0, x1-x0))
    print('  equator left arm x %.1f..%.1f  y %.2f..%.2f  chord angle %.1f deg  sagitta %.2f grid; at stem centre y %.2f' % (x0, x1, y0, y1, ang, best, f((ji['sl']+ji['sr'])/2)))
    xr0 = ji['sr']+p['eq_gap']; xr1 = 32+(32-p['ring'])
    print('  right stub x %.1f..%.1f len %.1f' % (xr0, xr1, xr1-xr0))
    return q
def svg(p, fn, fill='#060606', bg='#fff'):
    g, q = jmark.union(p)
    d = path_to_d(g, 5, 96, 96)
    open(fn, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="83.2 83.2 345.6 345.6"><rect x="0" y="0" width="512" height="512" fill="%s"/><path fill="%s" d="%s"/></svg>' % (bg, fill, d))
if __name__ == '__main__':
    variants = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {'base': {}}
    for name, kw in variants.items():
        p = P(**kw); report(p, name); svg(p, 'v-%s.svg' % name)
