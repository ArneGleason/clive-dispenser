"""Untangle flipped and folded faces in a quad cage, locally, without changing its connectivity.
A face is bad if it points against the original surface (both the surface right under it and the
surface normal averaged over 1% of the height) or folds over a diagonal, or has shrunk to a sliver. Each vertex of a bad face (and its neighbours) is moved to the spot
in its own neighbourhood where its worst surrounding face is most open and best facing the surface:
candidates are the average of its neighbours plus a ring of trial points in the tangent plane, each
put back onto the original surface. A vertex on a crease line may only slide along that line, so the
traced loops stay. No vertex moves more than two of its edge lengths from where it started, except around a spot that stays stuck, where the limit grows step by step. Sweeps until nothing is flipped or folded; if a spot stays stuck, its crease vertices are freed.
Finally the moved area is relaxed (Laplacian, on the surface), taking only steps that keep every face good.
usage: python fix_flips.py ORIGINAL.glb CAGE.obj OUT.obj [--creases LINES_MESH.obj LINES.sharp] [--mark-before OUT.npy]"""
import sys, numpy as np, trimesh
from collections import defaultdict
from scipy.spatial import cKDTree
a = sys.argv
o = trimesh.load(a[1], force='mesh'); H = o.extents[1]
Po, Fi = trimesh.sample.sample_surface(o, 600_000, seed=0); No = o.face_normals[Fi]; To = cKDTree(Po)
idx = To.query_ball_point(Po, 0.01 * H, workers=-1)
Ns = np.array([No[i].sum(0) for i in idx]); Ns /= np.linalg.norm(Ns, axis=1)[:, None]
V = np.array([list(map(float, l.split()[1:4])) for l in open(a[2]) if l.startswith('v ')])
F = [[int(t.split('/')[0]) - 1 for t in l.split()[1:]] for l in open(a[2]) if l.startswith('f ')]
nbr = defaultdict(set); vf = defaultdict(list)
for i, f in enumerate(F):
    for k in range(len(f)):
        nbr[f[k]].add(f[(k + 1) % len(f)]); nbr[f[(k + 1) % len(f)]].add(f[k]); vf[f[k]].append(i)
tang = {}
if '--creases' in a:
    lm, ls = a[a.index('--creases') + 1], a[a.index('--creases') + 2]
    LV = np.array([list(map(float, l.split()[1:4])) for l in open(lm) if l.startswith('v ')])
    LF = [[int(t) - 1 for t in l.split()[1:4]] for l in open(lm) if l.startswith('f ')]
    segs = {tuple(sorted((LF[f][e], LF[f][(e + 1) % 3]))) for _, f, e in
            (tuple(map(int, r.split(','))) for r in open(ls).read().split()[1:])}
    S = np.array([(LV[p], LV[q]) for p, q in segs])
    pts = np.concatenate([S[:, 0] + (S[:, 1] - S[:, 0]) * t for t in np.linspace(0, 1, 6)])
    dirs = np.tile(S[:, 1] - S[:, 0], (6, 1)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    dl, kl = cKDTree(pts).query(V)
    for v in np.where(dl < 0.003 * H)[0]: tang[v] = dirs[kl[v]]
def ref(p): return Ns[To.query(p)[1]]
def quality(f, P, n):
    """>0 when, split along one of its diagonals, both halves face along n and bend less than 90 deg."""
    
    if len(f) == 3: return np.cross(P[1] - P[0], P[2] - P[0]) @ n
    best = -np.inf
    for i, j, k, l in ((0, 1, 2, 3), (1, 2, 3, 0)):      # the two ways to split along a diagonal
        t1 = np.cross(P[j] - P[i], P[k] - P[i]); t2 = np.cross(P[k] - P[i], P[l] - P[i])
        bend = (t1 @ t2) / (np.linalg.norm(t1) + np.linalg.norm(t2) + 1e-15)   # < 0: bent past 90 deg
        best = max(best, min(t1 @ n, t2 @ n, bend))
    return best
FC = lambda: np.array([V[f].mean(0) for f in F])
FR = ref(FC())
PoF, FiF = trimesh.sample.sample_surface(o, 3_000_000, seed=0); TF = cKDTree(PoF); NoF = o.face_normals[FiF]
def badfaces():
    C = FC(); k = TF.query(C)[1]; raw = NoF[k]    # also: against the unsmoothed surface right under it
    return np.array([quality(f, V[f], FR[i]) <= EPS or quality(f, V[f], raw[i]) <= EPS for i, f in enumerate(F)])
# slivers count as bad too: a face must keep at least 0.5% of the typical face's area
EPS = 0.005 * np.median([np.linalg.norm(np.cross(V[f][2] - V[f][0], V[f][-1] - V[f][1])) for f in F])
def snap(p):   # onto the closest point of the dense surface sample (a tangent-plane snap overshoots at sharp rims)
    return PoF[TF.query(p)[1]].copy()
V0 = V.copy(); CAP = {}
E0 = {v: np.mean([np.linalg.norm(V0[u] - V0[v]) for u in nbr[v]]) for v in nbr}   # edge length at the start
B0 = badfaces(); print(f'start: {B0.sum()} bad faces (flipped or folded)')
if '--mark-before' in a: np.save(a[a.index('--mark-before') + 1], np.where(B0)[0])
ang = np.linspace(0, 2 * np.pi, 16, endpoint=False)
def untangle(maxsweeps):
    global FR
    stall, last = 0, None
    for sweep in range(maxsweeps):
        B = badfaces()
        if not B.any(): break
        nb = B.sum(); stall = stall + 1 if last is not None and nb >= last else 0; last = min(nb, last or nb)
        if stall >= 4:   # stuck: let the crease vertices of the remaining bad faces move freely
            for i in np.where(B)[0]:
                for v in F[i]:
                    if v in tang: tang.pop(v); freed.add(v)
                    for u in nbr[v] | {v}: CAP[u] = CAP.get(u, 2) + 1   # and let that spot move a bit further
            stall = 0
        act = {v for i in np.where(B)[0] for v in F[i]}; act |= {u for v in act for u in nbr[v]}
        for v in sorted(act):
            n = ref(V[v]); e = np.mean([np.linalg.norm(V[u] - V[v]) for u in nbr[v]])
            u1 = np.cross(n, [1, 0, 0] if abs(n[0]) < .9 else [0, 1, 0]); u1 /= np.linalg.norm(u1); u2 = np.cross(n, u1)
            m = V[list(nbr[v])].mean(0)
            cand = [V[v].copy(), m] + [V[v] + e * s * (np.cos(t) * u1 + np.sin(t) * u2) for s in ((0.15, 0.35, 0.6) if CAP.get(v, 2) <= 2 else (0.15, 0.35, 0.6, 1.0, 1.5)) for t in ang]
            if v in tang:
                t_ = tang[v]; cand = [V[v] + ((c - V[v]) @ t_) * t_ for c in cand]
            best, bq = None, -np.inf
            for ci, c in enumerate(cand):
                c = snap(c) if ci else c
                if ci and np.linalg.norm(c - V0[v]) > CAP.get(v, 2) * E0[v]: continue      # stay within CAP edge lengths of the start
                old = V[v].copy(); V[v] = c
                q = min(quality(F[i], V[F[i]], FR[i]) for i in vf[v])
                q -= 1e-4 * e * e * np.linalg.norm(c - m) / e    # mild preference for the even spot
                V[v] = old
                if q > bq: bq, best = q, c
            V[v] = best
        FR = ref(FC())
        nb_ = badfaces().sum()
        if nb_ == 0: break
    return badfaces().sum()

def relax(iters):
    global FR
    # relax: smooth every vertex that moved (and its ring) toward the average of its neighbours, back on
    # the surface, but only take a step if no face around it turns bad; removes the spikes untangling leaves
    C_ = FC(); kraw = TF.query(C_)[1]; RAW = NoF[kraw]
    moved = {v for v in range(len(V)) if np.linalg.norm(V[v] - V0[v]) > 1e-9}
    zone = moved | {u for v in moved for u in nbr[v]}
    def ok(v):
        return min(min(quality(F[i], V[F[i]], FR[i]), quality(F[i], V[F[i]], RAW[i])) for i in vf[v]) > EPS
    taken = 0
    for it in range(iters):
        for v in sorted(zone):
            m = V[list(nbr[v])].mean(0); n = ref(V[v]); d = 0.5 * (m - V[v]); d -= (d @ n) * n
            if v in tang: d = (d @ tang[v]) * tang[v]
            old = V[v].copy(); V[v] = V[v] + d
            V[v] = snap(V[v])
            if ok(v): taken += 1
            else: V[v] = old
        FR = ref(FC()); RAW = NoF[TF.query(FC())[1]]
    return len(zone)

freed = set()
nb = untangle(100); print(f'untangle: {nb} bad faces left')
for rnd in range(4):
    z = relax(10); nb = untangle(100)
    print(f'relax round {rnd + 1} ({z} vertices): {nb} bad faces left after re-untangling')
with open(a[3], 'w') as fh:
    fh.write(''.join(f'v {x:.6f} {y:.6f} {z:.6f}\n' for x, y, z in V))
    fh.write(''.join('f ' + ' '.join(str(i + 1) for i in f) + '\n' for f in F))
print(f'{len(tang)} crease vertices kept on their lines ({len(freed)} freed to untangle); wrote {a[3]}')
