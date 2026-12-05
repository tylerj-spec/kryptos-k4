#!/usr/bin/env python3
"""R131 primary implementation (PREREGISTRATION sections 1 and 4). AMSCO placements of the 24 published positions,
vectorised over column orders, and the exact periodic crib-consistency check over distinct placements by pairwise
divisibility masks. Library module; reads nothing by itself."""
import itertools

import numpy as np

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
N = 97
POS = np.array(list(range(21, 34)) + list(range(63, 74)))
WIDTHS = range(2, 10)
VARIANTS = [(op, pa, ca) for ca in ("AZ", "KRY") for pa in ("AZ", "KRY") for op in ("VIG", "BEAU")]
VNAMES = [f"{op}_{pa}_{ca}" for op, pa, ca in VARIANTS]
ORDERS = ("TS", "ST")
RANK = {"AZ": np.array([AZ.index(c) for c in AZ]), "KRY": np.array([KRY.index(c) for c in AZ])}
_A, _B = np.triu_indices(len(POS), 1)
DIVMASK = np.zeros(N + 1, dtype=np.uint32)
for _d in range(1, N + 1):
    for _p in range(1, 27):
        if _d % _p == 0:
            DIVMASK[_d] |= np.uint32(1 << _p)
ALL_PERIODS = np.uint32(sum(1 << p for p in range(1, 27)))


def layout(w, s0, conv):
    cols = [[] for _ in range(w)]
    i = r = 0
    while i < N:
        size = s0 if (conv == "same" or r % 2 == 0) else 3 - s0
        for c in range(w):
            if i >= N:
                break
            take = min(size, N - i)
            cols[c].extend(range(i, i + take))
            i += take
            size = 3 - size
        r += 1
    return cols


def blocks():
    """Canonical blocks (w, s0, conv, direction, first setting id, count)."""
    out, start = [], 0
    for w in WIDTHS:
        n = 1
        for k in range(2, w + 1):
            n *= k
        for s0 in (1, 2):
            for conv in ("alternate", "same"):
                for direction in ("forward", "inverse"):
                    out.append((w, s0, conv, direction, start, n))
                    start += n
    return out


def setting(sid):
    """Parameters of setting id sid (canonical order)."""
    for w, s0, conv, direction, start, n in blocks():
        if start <= sid < start + n:
            sigma = next(itertools.islice(itertools.permutations(range(w)), sid - start, None))
            return {"id": int(sid), "w": w, "s0": s0, "rows": conv, "direction": direction, "read_order": list(sigma)}
    raise IndexError(sid)


def _block_positions(w, s0, conv, direction, sig):
    cols = layout(w, s0, conv)
    L = np.array([len(c) for c in cols])
    lens = L[sig]
    cum = np.cumsum(lens, axis=1)
    prev = cum - lens
    if direction == "forward":
        rank = np.argsort(sig, axis=1)
        start = np.take_along_axis(prev, rank, axis=1)
        colof = np.empty(N, dtype=np.int64)
        within = np.empty(N, dtype=np.int64)
        for c, cl in enumerate(cols):
            for k, i in enumerate(cl):
                colof[i], within[i] = c, k
        return start[:, colof[POS]] + within[POS]
    pad = np.full((w, int(L.max())), -1, dtype=np.int64)
    for c, cl in enumerate(cols):
        pad[c, :len(cl)] = cl
    rows = np.arange(sig.shape[0])
    out = np.empty((sig.shape[0], len(POS)), dtype=np.int64)
    for a, i in enumerate(POS):
        k = (cum <= i).sum(axis=1)
        out[:, a] = pad[sig[rows, k], i - prev[rows, k]]
    return out


def placements():
    """(settings, 24) int8: ciphertext position of each published plaintext position, canonical order."""
    parts, sigs = [], {}
    for w, s0, conv, direction, start, n in blocks():
        if w not in sigs:
            sigs[w] = np.array(list(itertools.permutations(range(w))), dtype=np.int64)
        parts.append(_block_positions(w, s0, conv, direction, sigs[w]).astype(np.int8))
    return np.concatenate(parts)


def distinct(P):
    U, inv, mult = np.unique(P, axis=0, return_inverse=True, return_counts=True)
    return U, inv.reshape(-1), mult


def check(U, ct_idx, crib_letters, chunk=65536):
    """Exact check over placements U (rows x 24). ct_idx: (97,) ints 0..25 (A..Z); crib_letters: 24 letters at POS.
    Returns alive[order] = (8, rows) uint32 with bit p set when (placement, variant) passes at period p."""
    ct_idx = np.asarray(ct_idx)
    cp = np.array([AZ.index(c) for c in crib_letters])
    prank = {a: RANK[a][cp] for a in ("AZ", "KRY")}
    dP = {a: (prank[a][_A] - prank[a][_B]) % 26 for a in ("AZ", "KRY")}
    m_st = DIVMASK[np.abs(POS[_A] - POS[_B])]
    alive = {o: np.zeros((len(VARIANTS), len(U)), dtype=np.uint32) for o in ORDERS}
    for s in range(0, len(U), chunk):
        Pc = U[s:s + chunk].astype(np.int64)
        letters = ct_idx[Pc]
        X = {}
        for ca in ("AZ", "KRY"):
            cr = RANK[ca][letters]
            X[ca] = (cr[:, _A] - cr[:, _B]) % 26
        for o in ORDERS:
            M = DIVMASK[np.abs(Pc[:, _A] - Pc[:, _B])] if o == "TS" else np.broadcast_to(m_st, (len(Pc), len(_A)))
            for v, (op, pa, ca) in enumerate(VARIANTS):
                tgt = dP[pa] if op == "VIG" else (-dP[pa]) % 26
                killed = np.bitwise_or.reduce(np.where(X[ca] != tgt, M, np.uint32(0)), axis=1)
                alive[o][v, s:s + chunk] = ALL_PERIODS & ~killed
    return alive


def counts(alive, mult):
    """Per order, variant, period: passing distinct placements and passing settings."""
    out = {}
    for o in ORDERS:
        out[o] = {}
        for v, name in enumerate(VNAMES):
            a = alive[o][v]
            out[o][name] = {str(p): [int(((a >> np.uint32(p)) & 1).sum()),
                                     int(mult[((a >> np.uint32(p)) & 1).astype(bool)].sum())] for p in range(1, 27)}
    return out
