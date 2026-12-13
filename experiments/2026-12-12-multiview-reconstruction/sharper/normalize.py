"""Put a generated mesh in the 2mv frame (glTF Y up, face toward +Z, height -1..1, centred),
keep the largest component and decimate to at most 1.5M faces. The rotation is picked from
24 axis-aligned candidates by silhouette IoU against inputs/front.png and inputs/left.png.
usage: python normalize.py IN.glb OUT.glb [ROT]
ROT (9 comma-separated ints, row-major) forces the rotation; a front-only mesh is
front/back symmetric in silhouette, so IoU cannot tell which way it faces."""
import sys, itertools, numpy as np, trimesh, fast_simplification
from PIL import Image
from scipy import ndimage
m = trimesh.load(sys.argv[1], force='mesh')
parts = m.split(only_watertight=False)
m = max(parts, key=lambda p: len(p.faces))
# sheet registration (see hybrid/README): front px -> X,Y and left px -> Z,Y
def sil(name, H=840, W=420):
    return np.array(Image.open(f'inputs/{name}.png'))[..., 3] > 128
FR, LE = sil('front'), sil('left')
def raster(u, v, shape):
    img = np.zeros(shape, bool)
    i = np.clip(v.round().astype(int), 0, shape[0] - 1); j = np.clip(u.round().astype(int), 0, shape[1] - 1)
    img[i, j] = True
    return ndimage.binary_fill_holes(ndimage.binary_closing(img, iterations=3))
def iou(a, b): return (a & b).sum() / (a | b).sum()
rots = []
for perm in itertools.permutations(range(3)):
    for signs in itertools.product([1, -1], repeat=3):
        R = np.zeros((3, 3)); R[range(3), perm] = signs
        if np.linalg.det(R) > 0: rots.append(R)
V0 = m.vertices
S = V0[np.random.default_rng(0).choice(len(V0), min(400000, len(V0)), replace=False)]
best = None
for R in rots:
    P = S @ R.T
    lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; s = 1.99 / (hi[1] - lo[1])
    P = (P - [c[0], lo[1], c[2]]) * s - [0, 0.999, 0]
    fpx = (P[:, 0] + 0.4928) / 1.0513 * 420; fpy = (1.0167 - P[:, 1]) / 2.0455 * 840
    spx = (0.661 - P[:, 2]) / 1.2965 * 530; spy = (1.0225 - P[:, 1]) / 2.0511 * 840
    sc = iou(raster(fpx, fpy, FR.shape), FR) + iou(raster(spx, spy, LE.shape), LE)
    if best is None or sc > best[0]: best = (sc, R)
sc, R = best
if len(sys.argv) > 3:
    R = np.array([int(x) for x in sys.argv[3].split(',')], float).reshape(3, 3)
V = V0 @ R.T
lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2; s = 1.99 / (hi[1] - lo[1])
V = (V - [c[0], lo[1], c[2]]) * s - [0, 0.999, 0]
F = m.faces
if len(F) > 1_500_000:
    V, F = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), 1 - 1_500_000 / len(F))
out = trimesh.Trimesh(V, F, process=False)
out.export(sys.argv[2])
print(sys.argv[2], 'rot', R.astype(int).tolist(), 'IoU sum %.3f' % sc, len(out.faces), 'faces')
