"""Export the original body B for viewer.html, decimated to 400k triangles so the page stays small.
usage: python export_original.py ORIGINAL.glb OUT_DIR   -> O_pos.f32 (xyz, Y up), O_tri.u32
ORIGINAL is the largest piece of ../../raw/full_s7_o384.glb (698k triangles)."""
import sys, os, numpy as np, trimesh, fast_simplification
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
m = trimesh.load(src, force='mesh')
if len(m.faces) > 400_000:   # keep the largest piece only (drops a few tiny floaters)
    m = max(m.split(only_watertight=False), key=lambda c: len(c.faces))
P, T = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int64), target_count=400_000)
P.astype(np.float32).tofile(f'{out}/O_pos.f32'); T.astype(np.uint32).tofile(f'{out}/O_tri.u32')
print(f'original: {len(P):,} verts, {len(T):,} triangles')
