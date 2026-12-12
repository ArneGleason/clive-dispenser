"""Rebuild a broken (non-manifold, mixed-winding) mesh as one clean closed surface: splat the
surface into a voxel grid, close and fill it, then marching cubes. TRELLIS.2's output needs it.
usage: python voxel_remesh.py IN.glb OUT.glb [pitch]"""
import sys, time, numpy as np, trimesh, fast_simplification
from scipy import ndimage
from skimage.measure import marching_cubes
t = time.time()
pitch = float(sys.argv[3]) if len(sys.argv) > 3 else 0.002
m = trimesh.load(sys.argv[1], force='mesh')
lo = m.bounds[0] - 6 * pitch
shape = np.ceil((m.bounds[1] - m.bounds[0]) / pitch).astype(int) + 12
occ = np.zeros(shape, bool)
tri = m.triangles; area = m.area_faces
for chunk in np.array_split(np.arange(len(tri)), 40):     # ~4 samples per voxel face-area
    T, A = tri[chunk], area[chunk]
    n = np.maximum(1, (A / pitch ** 2 * 16).astype(int))
    idx = np.repeat(np.arange(len(T)), n)
    r = np.random.random((len(idx), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]
    P = T[idx, 0] + r[:, :1] * (T[idx, 1] - T[idx, 0]) + r[:, 1:] * (T[idx, 2] - T[idx, 0])
    ijk = ((P - lo) / pitch).astype(int)
    occ[ijk[:, 0], ijk[:, 1], ijk[:, 2]] = True
print('splat', round(time.time() - t), 's', shape)
occ = ndimage.binary_dilation(occ, iterations=3)
full = ndimage.binary_fill_holes(occ)
# an open base (or any big hole) defeats the 3D fill, so also fill each horizontal slice
for j in range(occ.shape[1]):
    full[:, j, :] |= ndimage.binary_fill_holes(occ[:, j, :])
occ = full
occ = ndimage.binary_erosion(occ, iterations=3)
f = ndimage.gaussian_filter(occ.astype(np.float32), 0.8)
print('fill', round(time.time() - t), 's')
V, F, _, _ = marching_cubes(f, 0.5)
V = V * pitch + lo
out = trimesh.Trimesh(V, F[:, ::-1] if False else F, process=False)
parts = out.split(only_watertight=False); out = max(parts, key=lambda p: len(p.faces))
if out.volume < 0: out.invert()
V, F = out.vertices, out.faces
if len(F) > 1_500_000:
    V, F = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), 1 - 1_500_000 / len(F))
out = trimesh.Trimesh(V, F, process=False)
out.export(sys.argv[2])
print(sys.argv[2], len(out.faces), 'faces', round(time.time() - t), 's')
