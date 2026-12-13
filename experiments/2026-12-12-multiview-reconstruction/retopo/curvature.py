"""Per-vertex principal curvatures at a chosen scale (fit of the normal change dn = S dp over all
vertices within R % of height), plus ridge/valley non-maximum suppression along the principal direction.
import: curv(V, F, R) -> kmax, kmin, dmax, dmin, N  (curvatures in units of 1/height)"""
import numpy as np
from scipy.spatial import cKDTree
def vnormals(V, F):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], fn)
    return N / np.linalg.norm(N, axis=1)[:, None]
def curv(V, F, R):
    H = np.ptp(V[:, 1]); N = vnormals(V, F); T = cKDTree(V)
    kmax = np.zeros(len(V)); kmin = np.zeros(len(V)); dmax = np.zeros_like(V); dmin = np.zeros_like(V)
    nb = T.query_ball_point(V, R / 100 * H)
    for i, idx in enumerate(nb):
        n = N[i]; a = np.cross(n, [1, 0, 0] if abs(n[0]) < .9 else [0, 1, 0]); a /= np.linalg.norm(a); b = np.cross(n, a)
        idx = [j for j in idx if j != i and N[j] @ n > 0.3]
        if len(idx) < 5: continue
        dp = V[idx] - V[i]; dn = N[idx] - n
        P = np.c_[dp @ a, dp @ b]; Q = np.c_[dn @ a, dn @ b]
        w = np.exp(-(np.linalg.norm(dp, axis=1) / (R / 100 * H)) ** 2 * 2)[:, None]
        S = np.linalg.lstsq(P * w, Q * w, rcond=None)[0]; S = (S + S.T) / 2
        ev, evec = np.linalg.eigh(S)          # dn = S dp: positive = convex (normals spread)
        kmin[i], kmax[i] = ev[0] * H, ev[1] * H
        dmin[i] = evec[0, 0] * a + evec[1, 0] * b; dmax[i] = evec[0, 1] * a + evec[1, 1] * b
    return kmax, kmin, dmax, dmin, N, T
