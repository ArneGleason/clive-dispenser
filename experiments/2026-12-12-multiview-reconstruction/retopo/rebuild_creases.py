"""Rebuild long, continuous crease lines from the broken dashes a soft mesh gives.
1. score every edge by principal curvature at a broad scale (--radius % of height), valley or ridge;
2. seeds: edges above HIGH (curvature x height) (the clear dashes), valleys and ridges separately;
3. from each dash end, trace forward along the strongest, best-aligned edge (hysteresis like an
   edge detector): carry on through weak stretches up to GAP % of height, stop and drop the tail
   if no crease (>= LOW) comes back, join when it meets another line; thin ladders;
4. prune short dangling spurs, keep only runs longer than MIN_LEN % of height;
5. write a QuadWild .sharp file (both half-edges, 0 = concave, 1 = convex) and a summary.
usage: python rebuild_creases.py MESH.obj OUT.sharp [--radius 2.5] [--high 60] [--low 25] [--gap 3] [--min 12] [--spur 2.5] [--relax-out MESH.obj --relax 6]"""
import sys, numpy as np, heapq
from collections import defaultdict
a = sys.argv
def opt(k, d): return float(a[a.index(k) + 1]) if k in a else d
HIGH, LOW, GAP, MINL, SPUR = opt('--high', 60), opt('--low', 25), opt('--gap', 3), opt('--min', 12), opt('--spur', 2.5)
V = np.array([list(map(float, l.split()[1:4])) for l in open(a[1]) if l.startswith('v ')])
F = np.array([[int(t.split('/')[0]) - 1 for t in l.split()[1:4]] for l in open(a[1]) if l.startswith('f ')])
H = np.ptp(V[:, 1])
# edges -> two faces
ef = defaultdict(list)
for fi, f in enumerate(F):
    for k in range(3): ef[tuple(sorted((f[k], f[(k + 1) % 3])))].append((fi, k))
edges = [e for e, l in ef.items() if len(l) == 2]
eid = {e: i for i, e in enumerate(edges)}
E = np.array(edges)
# crease score from principal curvatures at a broad scale (see curvature.py): a valley edge scores
# min(-kmin) of its two ends, a ridge edge min(kmax); ends that are not the local extreme across the
# crease (non-maximum suppression along the principal direction) count half, which keeps lines thin
sys.path.insert(0, __import__('os').path.dirname(__file__) or '.')
from curvature import curv
kmax, kmin, dmax, dmin, VN, T = curv(V, F, opt('--radius', 2.5))
h = opt('--radius', 2.5) / 100 * H
def nms(k, d):
    _, ip = T.query(V + d * h * 0.6); _, im = T.query(V - d * h * 0.6)
    return (k >= k[ip]) & (k >= k[im])
val_v = -kmin * np.where(nms(-kmin, dmin), 1, 0.5)
rid_v = kmax * np.where(nms(kmax, dmax), 1, 0.5)
sv = np.minimum(val_v[E[:, 0]], val_v[E[:, 1]]); sr = np.minimum(rid_v[E[:, 0]], rid_v[E[:, 1]])
s = np.where(sr > sv, sr, -sv)
# smooth the signed score over edges sharing a vertex (one pass) to fill 1-edge gaps in strength
vadj = defaultdict(list)
for i, (p, q) in enumerate(E): vadj[p].append(i); vadj[q].append(i)
L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
def chains(mask):
    adj = defaultdict(set)
    for i in np.where(mask)[0]: p, q = E[i]; adj[p].add(q); adj[q].add(p)
    return adj
gadj = defaultdict(list)
for i, (p, q) in enumerate(E): gadj[p].append((q, i)); gadj[q].append((p, i))
def components(adj):
    seen, comps = set(), []
    for v in adj:
        if v in seen: continue
        st, c = [v], []
        seen.add(v)
        while st:
            x = st.pop(); c.append(x)
            for y in adj[x]:
                if y not in seen: seen.add(y); st.append(y)
        comps.append(c)
    return comps
def comp_len(adj, c):
    return sum(np.linalg.norm(V[x] - V[y]) for x in c for y in adj[x] if x < y)
out_edges = {}
for kind, sg in (('valley', -1), ('ridge', 1)):
    strength = np.clip(s * sg, 0, None)
    mask = strength > HIGH                      # seeds: the clear dashes
    def step(x, t, sel):
        best, bi = None, -1
        for y, ei in gadj[x]:
            d = V[y] - V[x]; d /= np.linalg.norm(d) + 1e-12
            al = d @ t
            if al < 0.55: continue
            sc = strength[ei] * (0.5 + al)
            if sel[ei]: sc += 1000              # prefer joining an existing line
            if best is None or sc > best: best, bi, by = sc, ei, y
        return (bi, by) if bi >= 0 else (None, None)
    added = 0
    adj = chains(mask)
    for v in [v for v in adj if len(adj[v]) == 1]:
        u = next(iter(adj[v])); t = V[v] - V[u]; t /= np.linalg.norm(t) + 1e-12
        x, path, gap, last_strong = v, [], 0.0, 0
        for _ in range(400):
            ei, y = step(x, t, mask)
            if ei is None: break
            path.append(ei)
            if mask[ei]: break                  # reached a line: keep the whole bridge
            if strength[ei] >= LOW: gap = 0.0; last_strong = len(path)
            else:
                gap += L[ei]
                if gap > GAP / 100 * H: path = path[:last_strong]; break
            nt = V[y] - V[x]; nt /= np.linalg.norm(nt) + 1e-12
            t = 0.6 * t + 0.4 * nt; t /= np.linalg.norm(t); x = y
        else: path = path[:last_strong]
        if path:
            mask[path] = True; added += 1
    # thin: a triangle with all three edges marked loses its weakest one
    for f in F:
        ids = [eid.get(tuple(sorted((f[k], f[(k + 1) % 3])))) for k in range(3)]
        if None not in ids and all(mask[ids]): mask[min(ids, key=lambda i: strength[i])] = False
    adj = chains(mask)
    # prune short dangling spurs repeatedly
    for _ in range(3):
        for v in [v for v in list(adj) if len(adj[v]) == 1]:
            path, x, ln = [v], v, 0.0
            while len(adj[x]) == 1 or (x != v and len(adj[x]) == 2):
                nxt = [y for y in adj[x] if y not in path]
                if not nxt: break
                ln += np.linalg.norm(V[nxt[0]] - V[x]); x = nxt[0]; path.append(x)
                if ln > SPUR / 100 * H: break
            if ln <= SPUR / 100 * H and len(adj[x]) >= 3:
                for p, q in zip(path[:-1], path[1:]): adj[p].discard(q); adj[q].discard(p)
        adj = defaultdict(set, {k: v for k, v in adj.items() if v})
    kept = [c for c in components(adj) if comp_len(adj, c) >= MINL / 100 * H]
    nlen = [comp_len(adj, c) / H * 100 for c in kept]
    for c in kept:
        for x in c:
            for y in adj[x]:
                if x < y: out_edges[eid[(x, y)]] = 1 if sg > 0 else 0
    print(f'{kind}: {mask.sum()} edges after bridging ({added} gaps bridged), {len(kept)} lines kept, '
          f'lengths % of height: {sorted(np.round(nlen, 0).astype(int).tolist(), reverse=True)}')
# straighten the zig-zag: slide each line vertex toward the middle of its two line neighbours, then
# back onto the surface (its own tangent plane), a few times; written as a new mesh with the same faces
if '--relax-out' in a:
    ladj = defaultdict(list)
    for i in out_edges: p, q = edges[i]; ladj[p].append(q); ladj[q].append(p)
    V2 = V.copy()
    for _ in range(int(opt('--relax', 6))):
        for v, nb in ladj.items():
            if len(nb) != 2: continue
            m = (V2[nb[0]] + V2[nb[1]]) / 2; d = m - V2[v]; d -= (d @ VN[v]) * VN[v]
            V2[v] += 0.5 * d
    # relax the ring around lines lightly so triangles next to a moved vertex stay well shaped
    ring = {u for v in ladj for u, _ in gadj[v]} - set(ladj)
    for _ in range(3):
        for v in ring:
            m = np.mean([V2[u] for u, _ in gadj[v]], 0); d = m - V2[v]; d -= (d @ VN[v]) * VN[v]; V2[v] += 0.5 * d
    op = a[a.index('--relax-out') + 1]
    with open(op, 'w') as fh:
        fh.write(''.join(f'v {x:.6f} {y:.6f} {z:.6f}\n' for x, y, z in V2))
        fh.write(''.join(f'f {p+1} {q+1} {r+1}\n' for p, q, r in F))
    print('relaxed mesh written to', op)
rows = []
for i, t in out_edges.items():
    for fi, k in ef[edges[i]]: rows.append(f'{t},{fi},{k}')
open(a[2], 'w').write(f'{len(rows)}\n' + '\n'.join(rows) + '\n')
print(len(out_edges), 'crease edges written to', a[2])
np.save(a[2].replace('.sharp', '_score.npy'), np.c_[E, s])
