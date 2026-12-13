"""Pack the exported levels and the original into one self-contained viewer.html (no network needed).
usage: python build_viewer.py DATA_DIR TEMPLATE.html OUT.html"""
import sys, json, gzip, base64, numpy as np
d, tpl, out = sys.argv[1:4]
def pack(a): return base64.b64encode(gzip.compress(a.tobytes(), 9)).decode()
def q16(P):
    lo, hi = P.min(0), P.max(0); q = np.round((P - lo) / (hi - lo) * 65535).astype(np.uint16)
    return pack(q), lo.tolist(), hi.tolist()
M = {}
names = {0: 'bare cage', 1: '1 subdivision', 2: '2 subdivisions', 3: '3 subdivisions'}
for L in range(4):
    P = np.fromfile(f'{d}/L{L}_pos.f32', np.float32).reshape(-1, 3); Q = np.fromfile(f'{d}/L{L}_quad.u32', np.uint32)
    nq = len(Q) // 4; ntri = int((Q.reshape(-1, 4)[:, 2] == Q.reshape(-1, 4)[:, 3]).sum())
    pos, lo, hi = q16(P)
    title = f'Level {L}: {nq - ntri:,} quads' + (f' + {ntri} triangles' if ntri else '')
    sub = ('The cage itself, as QuadWild traced it and fix_flips.py cleaned it.' if L == 0 else
           f'Catmull-Clark {names[L]}, with the Multires detail fitted to the original.')
    M[str(L)] = dict(pos=pos, lo=lo, hi=hi, quads=pack(Q), title=title, sub=sub, button=f'{L}')
P = np.fromfile(f'{d}/O_pos.f32', np.float32).reshape(-1, 3); T = np.fromfile(f'{d}/O_tri.u32', np.uint32)
pos, lo, hi = q16(P)
M['o'] = dict(pos=pos, lo=lo, hi=hi, tris=pack(T), title=f'Original body B: {len(T)//3:,} triangles',
              sub='The generated mesh, decimated from 698k triangles for this viewer. No quad wireframe.', button='Original (O)')
html = open(tpl).read().replace('/*DATA*/null', json.dumps({'meshes': M}))
open(out, 'w').write(html); print(out, f'{len(html)/1e6:.1f} MB')
