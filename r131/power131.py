#!/usr/bin/env python3
"""R131 power table (PREREGISTRATION section 3). Protocol constants only: the AMSCO settings, the 97-letter length and
the 24 published positions (21-33, 63-73). Reads no K4 file and no published letter.

For every AMSCO setting (canonical order, PREREGISTRATION section 1) it places the 24 published positions by plain loops
and computes, for each order (TS: transpose, then substitute; ST: substitute, then transpose) and period p = 1..26, the
expected number of settings x variants that pass the crib check by chance when the ciphertext letters are independent
and uniform: E = 8 * sum over settings of 26 ** -(24 - number of distinct residues mod p). That expectation is exact
for a single setting and variant, because the 24 key values are then independent and uniform.
Usage: python3 -I r131/power131.py --out r131/data/POWER_TABLE.json"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np

N = 97
POS = list(range(21, 34)) + list(range(63, 74))
WIDTHS = range(2, 10)
N_VARIANTS = 8
POWER_BAR = 0.01


def layout(w, s0, conv, n=N):
    """Plaintext indices in each column, top to bottom, cells flattened."""
    cols = [[] for _ in range(w)]
    i = r = 0
    while i < n:
        size = s0 if (conv == "same" or r % 2 == 0) else 3 - s0
        for c in range(w):
            if i >= n:
                break
            take = min(size, n - i)
            cols[c].extend(range(i, i + take))
            i += take
            size = 3 - size
        r += 1
    return cols


def settings():
    """Canonical order: width, first cell size, row-start rule, direction, column read order (lexicographic)."""
    for w in WIDTHS:
        for s0 in (1, 2):
            for conv in ("alternate", "same"):
                for direction in ("forward", "inverse"):
                    for sigma in itertools.permutations(range(w)):
                        yield w, s0, conv, direction, sigma


def positions_all():
    out = []
    cache = {}
    for w, s0, conv, direction, sigma in settings():
        key = (w, s0, conv)
        if key not in cache:
            cache[key] = layout(w, s0, conv)
        cols = cache[key]
        order = [i for c in sigma for i in cols[c]]          # forward: ct[j] = pt[order[j]]
        if direction == "forward":
            where = {i: j for j, i in enumerate(order)}
            out.append([where[i] for i in POS])
        else:                                               # inverse: ct[order[i]] = pt[i]
            out.append([order[i] for i in POS])
    return np.array(out, dtype=np.int8)


def n_classes(res):
    r = np.sort(res, axis=1)
    return 1 + (np.diff(r, axis=1) != 0).sum(axis=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    out = ap.parse_args().out
    P = positions_all()
    U, mult = np.unique(P, axis=0, return_counts=True)
    posa = np.array(POS)
    E_set, E_dist = {"TS": {}, "ST": {}}, {"TS": {}, "ST": {}}
    for p in range(1, 27):
        k = n_classes(U.astype(np.int64) % p)
        w = 26.0 ** -(24 - k)
        E_set["TS"][p] = N_VARIANTS * float((mult * w).sum())
        E_dist["TS"][p] = N_VARIANTS * float(w.sum())
        kst = len(set((posa % p).tolist()))
        E_set["ST"][p] = N_VARIANTS * len(P) * 26.0 ** -(24 - kst)
        E_dist["ST"][p] = N_VARIANTS * len(U) * 26.0 ** -(24 - kst)
    res = {"round": "R131", "settings": int(len(P)), "distinct_position_tuples": int(len(U)),
           "positions_sha256": hashlib.sha256(np.ascontiguousarray(P).tobytes()).hexdigest(),
           "variants": N_VARIANTS, "power_bar": POWER_BAR,
           "E_settings": {o: {str(p): float(f"{v:.6g}") for p, v in d.items()} for o, d in E_set.items()},
           "E_distinct": {o: {str(p): float(f"{v:.6g}") for p, v in d.items()} for o, d in E_dist.items()},
           "power_periods": {o: [p for p in range(1, 27) if E_set[o][p] <= POWER_BAR] for o in ("TS", "ST")},
           "family_expectation_over_power_cells": float(f"{sum(E_set[o][p] for o in E_set for p in range(1, 27) if E_set[o][p] <= POWER_BAR):.6g}")}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: res[k] for k in ("settings", "distinct_position_tuples", "power_periods",
                                          "family_expectation_over_power_cells")}))


if __name__ == "__main__":
    main()
