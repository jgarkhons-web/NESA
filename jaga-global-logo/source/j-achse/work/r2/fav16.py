import sys, json, subprocess
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..'))
import jmark, geom
T = __import__('os').path.join(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..'), '..', 'werkzeuge', 'render.js')
B = dict(R=7, ring=2, pole=2, stem=9, hook=6, term=9, bottom=11, eq=7, gap=1, right_stub=True)
for name, over in json.loads(sys.argv[1]):
    s = dict(B); s.update(over)
    g, q = jmark.pixel16(s)
    d = geom.path_to_d(g)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><rect width="16" height="16" rx="3" fill="#060606"/><path fill="#c9ced6" d="{d}"/></svg>'
    open(name + '.svg', 'w').write(svg)
    for w in (16, 32, 48):
        subprocess.run(['node', T, name + '.svg', f'_{name}_{w}.png', str(w), '#808080', '1'], check=True, capture_output=True)
    print(name, geom.count_segments(g))
