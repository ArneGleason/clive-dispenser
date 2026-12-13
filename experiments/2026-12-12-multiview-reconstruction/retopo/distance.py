"""Distance between a mesh and the original, as % of the figure's height (symmetric: samples of each
measured to the nearest dense sample of the other).
usage: python distance.py ORIGINAL.glb MESH [MESH...]"""
import sys, numpy as np, trimesh
from scipy.spatial import cKDTree
o = trimesh.load(sys.argv[1], force='mesh'); H = o.extents[1]
Po = o.sample(2_000_000, seed=0) if hasattr(o, 'sample') else None; To = cKDTree(Po)
for p in sys.argv[2:]:
    m = trimesh.load(p, force='mesh', process=False)
    Pm = trimesh.sample.sample_surface(m, 2_000_000, seed=1)[0]; Tm = cKDTree(Pm)
    a = To.query(Pm[::4])[0]; b = Tm.query(Po[::4])[0]; d = np.r_[a, b] / H * 100
    nq = sum(1 for l in open(p) if l.startswith('f ') and len(l.split()) == 5) if p.endswith('.obj') else 0
    print(f'{p}: {len(m.faces)} tris ({nq} quads in file)  mean {d.mean():.2f}%  95% {np.percentile(d, 95):.2f}%  max {d.max():.2f}% of height')
