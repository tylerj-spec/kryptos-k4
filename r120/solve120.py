#!/usr/bin/env python3
"""R120 solver S120 (PREREGISTRATION section 2): S105's stages 1-4 (r105/solve105.py) with three parameters, the
score table, the stage-3 size K3 and the stage-4 restarts R4 (K3 * R4 = 60 keeps S105's stage-4 cost), plus an
optional deterministic polish (steepest ascent over the 325 letter swaps of the final alphabet). Stage 1, stage 2 and
the stage-3 quick anneal are S105's own code. Synthetic use only."""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT / "r105")]
import solve105 as S  # noqa: E402

AZ = S.AZ
SCALE = S.SCALE
FOLD = {"C": "K", "Q": "K", "W": "V", "Y": "I", "J": "I", "Z": "S"}
_FOLD_IDX = np.array([AZ.index(FOLD.get(c, c)) for c in AZ], dtype=np.int64)


def load_tables():
    return np.load(HERE / "data/QP.npy").astype(np.int64), np.load(HERE / "data/QF.npy").astype(np.int64)


def combined_table(qp, qf, w):
    """QC(w)[q] = round((1 - w) * QP[q] + w * QF[fold(q)]) for every quadgram index q."""
    q = np.arange(26 ** 4)
    d = [(q // 26 ** k) % 26 for k in (3, 2, 1, 0)]
    fq = ((_FOLD_IDX[d[0]] * 26 + _FOLD_IDX[d[1]]) * 26 + _FOLD_IDX[d[2]]) * 26 + _FOLD_IDX[d[3]]
    return np.round((1 - w) * qp + w * qf[fq]).astype(np.int64)


def score_rows(T, P):
    idx = ((P[:, :-3] * 26 + P[:, 1:-2]) * 26 + P[:, 2:-1]) * 26 + P[:, 3:]
    return T[idx].sum(axis=1)


def anneal_batch(T, X, iters, gen, T0=S.T0):
    """S105's anneal_batch with the score table T passed in (same schedule and moves)."""
    K = X.shape[0]
    rows = np.arange(K)
    M = np.argsort(gen.random((K, 26)), axis=1)
    cur = score_rows(T, M[rows[:, None], X])
    best, bestM = cur.copy(), M.copy()
    for it in range(iters):
        t = T0 * (1 - it / iters) + 1e-3
        a = gen.integers(0, 26, K)
        b = gen.integers(0, 26, K)
        M2 = M.copy()
        M2[rows, a] = M[rows, b]
        M2[rows, b] = M[rows, a]
        s = score_rows(T, M2[rows[:, None], X])
        d = (s - cur) / SCALE
        acc = (d >= 0) | (gen.random(K) < np.exp(np.minimum(d, 0) / t))
        M[acc] = M2[acc]
        cur[acc] = s[acc]
        up = cur > best
        best[up] = cur[up]
        bestM[up] = M[up]
    return best, bestM


_PAIRS = [(a, b) for a in range(26) for b in range(a + 1, 26)]


def polish(T, x, perm):
    """Steepest ascent over all 325 swaps of perm (rank -> letter) for the rank sequence x."""
    perm = perm.copy()
    cur = int(score_rows(T, perm[x][None, :])[0])
    while True:
        Ms = np.repeat(perm[None, :], len(_PAIRS), axis=0)
        for k, (a, b) in enumerate(_PAIRS):
            Ms[k, a], Ms[k, b] = perm[b], perm[a]
        s = score_rows(T, Ms[:, x])
        k = int(np.argmax(s))
        if s[k] <= cur:
            return cur, perm
        cur, perm = int(s[k]), Ms[k].copy()


def solve(ct, B, L, s1, s2, rng, T, k3=10, r4=6, do_polish=False, trace=None):
    """S120 stages 1-4 (+ polish). Same return fields as S105.solve."""
    y = np.array([B.index(ch) for ch in ct])
    sig = -s1 * s2
    X0 = [S.chain_ranks(y, L, s1, s2, cc, [0] * L) for cc in range(26)]
    G = np.stack([S.sumsq_grid(X0[cc], L, sig) for cc in range(26)])
    flat = np.argsort(-G.reshape(-1), kind="stable")[:S.N_STAGE1]
    cands = [tuple(int(v) for v in np.unravel_index(f, G.shape)) for f in flat]
    xs = [S.apply_offsets(X0[z[0]], L, sig, (0,) + z[1:]) for z in cands]
    ng = np.array([S.ngram_stat(x) for x in xs])
    g1 = np.array([G[z] for z in cands])
    zsc = lambda v: (v - v.mean()) / (v.std() + 1e-12)  # noqa: E731
    stat2 = zsc(g1) + zsc(ng)
    s2_order = sorted(range(len(cands)), key=lambda i: -stat2[i])
    stage2 = s2_order[:S.K_STAGE2]
    gen = np.random.Generator(np.random.PCG64(rng.randrange(2 ** 63)))
    X2 = np.stack([xs[i] for i in stage2])
    q = np.concatenate([anneal_batch(T, X2[j:j + S.QUICK["chunk"]], S.QUICK["iters"], gen)[0]
                        for j in range(0, len(stage2), S.QUICK["chunk"])])
    quick = sorted(zip(q.tolist(), stage2), key=lambda t: (-t[0], t[1]))
    stage3 = [i for _, i in quick[:k3]]
    X3 = np.repeat(np.stack([xs[i] for i in stage3]), r4, axis=0)
    f, fm = anneal_batch(T, X3, S.FULL["iters"], gen)
    r = int(np.argmax(f))
    perm, i = fm[r], stage3[r // r4]
    score = int(f[r])
    if do_polish:
        score, perm = polish(T, xs[i], perm)
    z = cands[i]
    if trace is not None:
        z0 = tuple(trace["z0"])
        ti = cands.index(z0) if z0 in cands else None
        trace["stage1_rank"] = ti
        trace["stage2_rank"] = None if ti is None else s2_order.index(ti)
        trace["stage3_rank"] = None if ti not in stage2 else [j for _, j in quick].index(ti)
        trace["selected_is_truth"] = z == z0
    return {"score": score / SCALE, "plaintext": "".join(AZ[perm[v]] for v in xs[i]),
            "A": "".join(AZ[perm[v]] for v in range(26)), "c": z[0], "offsets": (0,) + z[1:],
            "grid_size": int(G.size)}
