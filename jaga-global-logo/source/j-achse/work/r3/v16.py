import sys, json
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..'))
import build, geom, jmark
from geom import path_to_d
V = {
 'A': dict(build.FAV[16]),
 'B': dict(build.FAV[16], j=dict(sx0=8, sx1=10, hx0=5, hx1=6, by0=11, by1=12, term=9, stem_top=2, ch=1, chs=1)),
 'C': dict(build.FAV[16], right_stub=False, j=dict(sx0=9, sx1=11, hx0=5, hx1=7, by0=11, by1=12, term=9, stem_top=2, ch=1, chs=1)),
 'D': dict(build.FAV[16], right_stub=False),
 'E': dict(build.FAV[16], eq_override={'L': {3: 6}}, right_stub=False, j=dict(sx0=9, sx1=11, hx0=5, hx1=7, by0=11, by1=12, term=9, stem_top=2, ch=1, chs=1)),
 'F': dict(build.FAV[16], eq_gap=1, j=dict(sx0=9, sx1=11, hx0=5, hx1=7, by0=11, by1=12, term=9, stem_top=2, ch=1, chs=1)),
}
args = []
for k, s in V.items():
    g, q = jmark.pixel_cut(build.M, s)
    r = jmark.clearances_of(q, q['ji']['sl'], q['ji']['sr'], q['ji']['boti'], 7 / 32)
    print(k, {a.split(' (')[0]: round(v[0], 2) for a, v in r.items()})
    d = path_to_d(geom.clean(g, 0.02, build.snap3))
    for mode, bg, fill in (('d', '<rect width="16" height="16" rx="3" fill="#060606"/>', '#c9ced6'), ('l', '', '#060606')):
        open(f'v16-{k}-{mode}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">{bg}<path fill="{fill}" d="{d}"/></svg>')
