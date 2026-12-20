#!/usr/bin/env python3
"""R143 exact check (type B, counts only): K3-style double rotation (strictblind/blind/routes.py `rot` and `rot-mixed`,
widths 4-28, both stage orders) with a K1/K2-style periodic keyword substitution that has one free alphabet.
Each published letter pins one entry of the free alphabet; a setting is feasible iff its pins are consistent and
injective (E0), or are after setting aside one published letter (DROP). C core in drk.c. Counts only."""
import ctypes
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "strictblind/blind"))
import routes as RT  # noqa: E402

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
POS = list(range(21, 34)) + list(range(63, 74))


def keyed(w):
    return "".join(dict.fromkeys(w + AZ))


FIXED = {"AZ": AZ, "KRY": keyed("KRYPTOS"), "PAL": keyed("PALIMPSEST"), "ABS": keyed("ABSCISSA")}
FNAMES = list(FIXED)
FINV = np.array([[FIXED[f].index(ch) for ch in AZ] for f in FNAMES], dtype=np.int32)
KEYWORDS = ["KRYPTOS", "PALIMPSEST", "ABSCISSA"]
KP = [(w, r) for w in KEYWORDS for r in range(len(w))]                         # 25
OPS = ["VIG", "VARB", "BEAU"]
SIDES = ["CA_free", "PA_free"]
CONVS = ["rank_in_fixed", "rank_in_AZ"]
KT = np.zeros((25, 2, 4, 97), dtype=np.int32)
for _a, (_w, _r) in enumerate(KP):
    for _t in range(97):
        _ch = _w[(_t + _r) % len(_w)]
        for _f in range(4):
            KT[_a, 0, _f, _t] = FINV[_f][AZ.index(_ch)]
            KT[_a, 1, _f, _t] = AZ.index(_ch)
ROUTE_NAMES = ([f"R{a}x{b}/{d}/{k}" for a in range(4, 29) for b in range(4, 29) for d in ("CW", "CCW") for k in ("fwd", "inv")]
               + [f"R{a}x{b}/{d}/{k}" for a in range(4, 29) for b in range(4, 29) for d in ("CW-CCW", "CCW-CW") for k in ("fwd", "inv")])
PERMS = [RT.rotation(n) if n.count("-") == 0 else RT.mixed_rotation(n) for n in ROUTE_NAMES]   # CT[j] = X[perm[j]]
_JJ = np.array([[RT.inv(p)[i] for i in POS] for p in PERMS], dtype=np.int32)                    # cipher index of published i
ORDERS = ["S_then_T", "T_then_S"]
J = np.concatenate([_JJ, _JJ])                                                                  # route-order = order*5000 + route
T = np.concatenate([np.tile(np.array(POS, dtype=np.int32), (len(_JJ), 1)), _JJ])               # key index: i (S_then_T) or j
R = len(J)                                                                                      # 10,000
CELLS = [(s, f, o, c, k) for s in range(2) for f in range(4) for o in range(3) for c in range(2) for k in range(25)]  # 1,200
N_SETTINGS = R * len(CELLS)                                                                     # 12,000,000

_LIB = None


def lib():
    global _LIB
    if _LIB is None:
        so = HERE / "out" / "drk.so"
        so.parent.mkdir(exist_ok=True)
        subprocess.run(["gcc", "-O3", "-shared", "-fPIC", str(HERE / "drk.c"), "-o", str(so)], check=True)
        _LIB = ctypes.CDLL(str(so))
        P = np.ctypeslib.ndpointer
        _LIB.run.argtypes = [ctypes.c_int, P(np.int32), P(np.int32), P(np.int32), P(np.int32), P(np.int32),
                             P(np.int32), P(np.int64), P(np.int64), ctypes.c_int, ctypes.c_int]
    return _LIB


def _call(ct, crib, ro_only=-1, cell_only=-1):
    c = np.array([AZ.index(ch) for ch in ct], dtype=np.int32)
    p = np.array([AZ.index(crib[i]) for i in POS], dtype=np.int32)
    e0, dr = np.zeros(len(CELLS), dtype=np.int64), np.zeros(len(CELLS), dtype=np.int64)
    lib().run(R, np.ascontiguousarray(J), np.ascontiguousarray(T), np.ascontiguousarray(KT), np.ascontiguousarray(FINV),
              c, p, e0, dr, ro_only, cell_only)
    return e0, dr


def counts(ct, crib):
    """{'E0': {...}, 'DROP': {...}} with totals and per-side / per-keyword sums. Counts only."""
    e0, dr = _call(ct, crib)
    out = {}
    for name, arr in (("E0", e0), ("DROP", dr)):
        d = {"TOTAL": int(arr.sum())}
        for si, s in enumerate(SIDES):
            d[s] = int(sum(arr[i] for i, cell in enumerate(CELLS) if cell[0] == si))
        for kw in KEYWORDS:
            d[kw] = int(sum(arr[i] for i, cell in enumerate(CELLS) if KP[cell[4]][0] == kw))
        out[name] = d
    return out


def probe(ct, crib, ro, cell, mode):
    e0, dr = _call(ct, crib, ro, cell)
    return bool((e0 if mode == "E0" else dr)[cell])
