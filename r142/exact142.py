#!/usr/bin/env python3
"""R142 exact check (type B, counts only): RX2-O (r94/reference.py) with one keyed wiring and one free wiring.
Every published position pins one entry of the free wiring; a setting is feasible iff its pins are consistent and
injective. Modes E0, DROP, X-1, X+1 (r142/PREREGISTRATION.md section 3). Returns counts only."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "r94"))
import reference as RX  # noqa: E402

AZ = RX.AZ
POS = list(range(21, 34)) + list(range(63, 74))
RUN_B = set(range(63, 74))
MODES = ("E0", "DROP", "X-1", "X+1")
LAB = RX.LABELS
KEYED = {}
for _a in ("KRY", "PAL", "ABS"):
    _w = [AZ.index(ch) for ch in RX.ALPH[_a]]
    KEYED[_a + "+"] = _w
    KEYED[_a + "-"] = RX.inverse(_w)
VARIANTS = [(k, rot) for k in KEYED for rot in ("R1", "R2")]          # 12

_S1 = np.zeros((len(LAB), 97), dtype=np.int64)
_S2 = np.zeros((len(LAB), 97), dtype=np.int64)
for _li, (_ei, _eo, _n, _r, _h, _d1, _d2) in enumerate(LAB):
    _a1, _a2 = RX.shifts(97, _n, _r, _h, _d1, _d2)
    _S1[_li], _S2[_li] = _a1, _a2
_EI = np.array([RX.A4.index(l[0]) for l in LAB])
_EO = np.array([RX.A4.index(l[1]) for l in LAB])
_IDXT = np.array([[RX.IDX[a][ch] for ch in AZ] for a in RX.A4])          # (4, 26): letter -> contact
_PA, _PB = np.triu_indices(24, 1)


def cipher_positions(mode):
    if mode in ("X-1", "X+1"):
        d = -1 if mode == "X-1" else 1
        return [j + d if j in RUN_B else j for j in POS]
    return list(POS)


def pins(ct, crib, mode):
    """For every label and variant: (node, value) arrays of shape (L, 24) for the free wiring's pinned entries."""
    cpos = cipher_positions(mode)
    p = np.array([AZ.index(crib[j]) for j in POS])
    c = np.array([AZ.index(ct[j]) for j in cpos])
    P, C = _IDXT[_EI][:, p], _IDXT[_EO][:, c]
    al, be = _S1[:, POS], _S2[:, POS]                                   # rotor state stays with the original position
    d = (al - be) % 26
    xA, yB = (P + al) % 26, (C + be) % 26
    out = {}
    for k, w in KEYED.items():
        K = np.array(w)
        Kinv = np.array(RX.inverse(w))
        out[(k, "R1")] = (yB, (K[xA] - d) % 26)                          # B[yB] = K[xA] - d
        out[(k, "R2")] = (xA, (Kinv[yB] + d) % 26)                       # A[xA] = K^-1[yB] + d
    return out


def feasible(node, val, drop=False):
    """Boolean (L,) per label: pins consistent and injective (DROP: after setting aside at most one pin)."""
    bad = (node[:, _PA] == node[:, _PB]) != (val[:, _PA] == val[:, _PB])   # (L, 276)
    nb = bad.sum(1)
    if not drop:
        return nb == 0
    li, pi = np.nonzero(bad)
    cnt = np.zeros(node.shape, dtype=np.int64)
    np.add.at(cnt, (li, _PA[pi]), 1)
    np.add.at(cnt, (li, _PB[pi]), 1)
    return (nb == 0) | (cnt.max(1) == nb)


def counts(ct, crib):
    """{mode: {variant 'KRY+/R1': feasible label count}} plus per-mode totals. Counts only."""
    res = {}
    for mode in MODES:
        pr = pins(ct, crib, "E0" if mode == "DROP" else mode)
        row = {f"{k}/{rot}": int(feasible(*pr[(k, rot)], drop=(mode == "DROP")).sum()) for k, rot in VARIANTS}
        row["TOTAL"] = sum(row.values())
        res[mode] = row
    return res


def feasible_one(ct, crib, mode, label_index, variant):
    """Main-path status of one setting (for the gate)."""
    pr = pins(ct, crib, "E0" if mode == "DROP" else mode)
    node, val = pr[variant]
    return bool(feasible(node[label_index:label_index + 1], val[label_index:label_index + 1], drop=(mode == "DROP"))[0])
