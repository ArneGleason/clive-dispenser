"""Health check of a quad cage against the original: holes, non-manifold edges, faces flipped
against the original surface, folded neighbours, and big local gaps.
usage: python cage_check.py ORIGINAL.glb CAGE.obj [CAGE.obj ...]"""
import sys, numpy as np, trimesh
from scipy.spatial import cKDTree
from collections import Counter
o = trimesh.load(sys.argv[1], force='mesh'); H = o.extents[1]
Po, Fo = trimesh.sample.sample_surface(o, 3_000_000, seed=0); To = cKDTree(Po)
for p in sys.argv[2:]:
    V = np.array([list(map(float, l.split()[1:4])) for l in open(p) if l.startswith('v ')])
    Fs = [[int(t.split('/')[0]) - 1 for t in l.split()[1:]] for l in open(p) if l.startswith('f ')]
    E = Counter(tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in Fs for i in range(len(f)))
    holes = sum(c == 1 for c in E.values()); nonman = sum(c > 2 for c in E.values())
    nonquad = sum(len(f) != 4 for f in Fs)
    C = np.array([V[f].mean(0) for f in Fs])
    N = np.array([np.cross(V[f[2]] - V[f[0]], V[f[3 % len(f)]] - V[f[1]]) for f in Fs])
    A = np.linalg.norm(N, axis=1); N = N / np.maximum(A, 1e-12)[:, None]
    d, k = To.query(C); tri = Fo[k]
    flip = (N * o.face_normals[tri]).sum(1) < 0
    # quads that fold over
    q = [f for f in Fs if len(f) == 4]
    n1 = np.cross(V[[f[1] for f in q]] - V[[f[0] for f in q]], V[[f[3] for f in q]] - V[[f[0] for f in q]])
    n2 = np.cross(V[[f[3] for f in q]] - V[[f[2] for f in q]], V[[f[1] for f in q]] - V[[f[2] for f in q]])
    m1 = np.cross(V[[f[2] for f in q]] - V[[f[1] for f in q]], V[[f[0] for f in q]] - V[[f[1] for f in q]])
    m2 = np.cross(V[[f[0] for f in q]] - V[[f[3] for f in q]], V[[f[2] for f in q]] - V[[f[3] for f in q]])
    # folded = bent past 90 degrees whichever diagonal it is split along (a bow-tie or a crease through it)
    folded = ((n1 * n2).sum(1) < 0) & ((m1 * m2).sum(1) < 0)
    degen = (A / 2 < (1e-4 * H) ** 2).sum()
    print(f'{p}: {len(Fs)} faces, {nonquad} non-quad, {holes} hole edges, {nonman} non-manifold edges, '
          f'{flip.sum()} faces flipped vs original ({flip.mean()*100:.1f}%), {folded.sum()} folded quads, {degen} degenerate, '
          f'faces >1% of height off surface: {(d/H>0.01).sum()}')
    if flip.any():
        ys = C[flip, 1]; print('   flipped faces by height (y):', np.histogram(ys, bins=[-1, -.6, -.2, .2, .45, .7, 1])[0], 'bins -1,-.6,-.2,.2,.45,.7,1')
        np.save(p.replace('.obj', '_flipped.npy'), np.where(flip)[0])
