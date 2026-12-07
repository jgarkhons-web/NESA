import sys, json
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..'))
import build, geom, jmark
from geom import path_to_d
B = build.FAV[24]
V = {
 'A': dict(B),
 'B': dict(B, j=dict(B['j'], hx0=7, hx1=10)),
 'D': dict(B, ring=2.5, pole=2, j=dict(B['j'], hx0=6, hx1=9)),
 'E': dict(B, ring=2.5, pole=2, j=dict(B['j'], hx0=7, hx1=10)),
}
for k, s in V.items():
    g, q = jmark.pixel_cut(build.M, s)
    r = jmark.clearances_of(q, q['ji']['sl'], q['ji']['sr'], q['ji']['boti'], 11 / 32)
    print(k, {a.split(' (')[0]: round(v[0], 2) for a, v in r.items()})
    d = path_to_d(geom.clean(g, 0.02, build.snap3))
    for mode, bg, fill in (('d', '<rect width="24" height="24" rx="4.5" fill="#060606"/>', '#c9ced6'), ('l', '', '#060606')):
        open(f'v24-{k}-{mode}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{bg}<path fill="{fill}" d="{d}"/></svg>')
