import sys, json, subprocess
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..'))
import jmark, geom
BASE = dict(cx=32, cy=32, R=32, ring=8.5, pole=8.5*0.875, line=7.2, wb=6.3, stem_r=40.2, stem_top=3.0,
            bowl_w=22.4, bowl_y=40.5, bowl_bottom=51.5, k_out=0.615, k_in=0.645, term_y=40.0, lead=0.0,
            eq_cx=32, eq_cy=27.5, eq_rx=26.5, eq_ry=4.5, eq_t=6.3, eq_gap=5.0, right_stub=True)
def make(over, name):
    p = dict(BASE); p.update(over)
    g, q = jmark.union(p)
    d = geom.path_to_d(g, 5, 96, 96)
    r, _ = jmark.clearances(p)
    rep = {k: round(v[0], 2) for k, v in r.items()}
    rep['segs'] = geom.count_segments(g)
    cx, cy, a = geom.centroid(g); rep['centroid'] = (round(cx, 2), round(cy, 2))
    jc = geom.centroid(q['j']); rep['J centroid'] = (round(jc[0], 2), round(jc[1], 2))
    for nm, bg, fg in (('d', '#060606', '#c9ced6'), ('l', 'white', '#060606')):
        open(f'{name}-{nm}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="83.2 83.2 345.6 345.6"><path fill="{fg}" d="{d}"/></svg>')
    return rep, d
if __name__ == '__main__':
    over = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    rep, d = make(over, sys.argv[1])
    print(json.dumps(rep))
