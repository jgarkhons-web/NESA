import sys, math; sys.path.insert(0, 'entwuerfe/dotglobe')
from geom import *
import build
cands = {
 'S1 1-3-3-3': dict(tilt=23.4, nodes=[(90,0),(45,0),(45,45),(45,-45),(0,0),(0,45),(0,-45),(-45,0),(-45,45),(-45,-45)], d0=0.36, shrink=0, rmin=1),
 'S2 2-3-3-3': dict(tilt=23.4, nodes=[(67.5,45),(67.5,-45),(45,0),(45,45),(45,-45),(0,0),(0,45),(0,-45),(-45,0),(-45,45),(-45,-45)], d0=0.34, shrink=0, rmin=1),
 'S3 2-3-3-2': dict(tilt=23.4, nodes=[(67.5,45),(67.5,-45),(45,0),(45,45),(45,-45),(0,0),(0,45),(0,-45),(-45,22.5),(-45,-22.5)], d0=0.34, shrink=0, rmin=1),
 'S5 3-3-3': dict(tilt=23.4, nodes=[(45,0),(45,45),(45,-45),(0,0),(0,45),(0,-45),(-45,0),(-45,45),(-45,-45)], d0=0.36, shrink=0, rmin=1),
 'S6 1-3-3-3 ell': dict(tilt=23.4, nodes=[(90,0),(45,0),(45,45),(45,-45),(0,0),(0,45),(0,-45),(-45,0),(-45,45),(-45,-45)], d0=0.37, shrink=0.12, rmin=0.8),
}
for k, prm in cands.items():
    build.report(prm, label=k)
    open(f'iter/{k.split()[0]}.svg','w').write(build.mark_svg(prm, '#c9ced6'))
