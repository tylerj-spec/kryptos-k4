#!/usr/bin/env python3
"""P34 (synthetic only): power of ciphertext-only lag statistics for O3 at 97 letters.

O3 (P33 menu p33-dev-menu-2): tableau AZ or KA, plaintext autokey at lag L in 24-33 with an L-letter primer,
mode VIG, VARB or BEAU. In the tableau's rank space, for every i with i + L < 97:
  VIG : C[i+L] - C[i] = P[i+L] - P[i-L]   (primer letter in place of P[i-L] when i < L)
  VARB: C[i] + C[i+L] = P[i+L] - P[i-L]
  BEAU: C[i] + C[i+L] = P[i-L] - P[i+L]
P[i+L] and P[i-L] are English letters 2L apart, so they are equal about as often as English's repeat rate
(about 0.066, against 1/26 = 0.038). The ciphertext-only predictions are therefore:
  VIG : more coincidences C[i] == C[i+L] at the autokey lag (alphabet-free);
  VARB, BEAU: more rank sums C[i] + C[i+L] == 0 (mod 26) at the autokey lag, in the tableau alphabet.

Statistics (30 per ciphertext): for L in 24..33, coin_L and sum0_L in AZ ranks and in KA ranks. Each is a count over
the 97 - L pairs. The reference null is uniform random letters (N2) from the same build; z-scores use its per-cell
mean and sd. Measured:
  - O3, per mode and alphabet: z at the true cell; the share whose true cell passes the null's 95% one-sided
    quantile when lag, mode and alphabet are KNOWN (oracle); the share whose largest z over all 30 cells passes the
    null's 95% and 99% scan quantiles; how often the largest cell is the true one;
  - false-positive rates of the same scan thresholds on N1 (random pad), O1 (English running key) and O2 (O1 with a
    free plaintext alphabet).

Input: a P33 DEVELOPMENT build (challenges.json + truth.json from builder.py --dev-seed). It reads no K4 file and no
published K4 letter or position. Usage:
  python3 -I audit/p34/lagstat_power.py BUILD_DIR --out RESULT.json
"""
import argparse
import hashlib
import json
import statistics
from pathlib import Path

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def keyed(word):
    out = []
    for c in word + AZ:
        if c not in out:
            out.append(c)
    return "".join(out)


KA = keyed("KRYPTOS")
LAGS = tuple(range(24, 34))
CELLS = tuple((rel, L) for L in LAGS for rel in ("coin", "sum0AZ", "sum0KA"))
RANK = {"AZ": {c: i for i, c in enumerate(AZ)}, "KA": {c: i for i, c in enumerate(KA)}}


def stats(ct):
    v = []
    for L in LAGS:
        n = len(ct) - L
        v.append(sum(ct[i] == ct[i + L] for i in range(n)))
        for a in ("AZ", "KA"):
            r = RANK[a]
            v.append(sum((r[ct[i]] + r[ct[i + L]]) % 26 == 0 for i in range(n)))
    return v


def ioc(ct):
    n = len(ct)
    return sum(ct.count(c) * (ct.count(c) - 1) for c in AZ) / (n * (n - 1))


def quantile(xs, q):
    s = sorted(xs)
    k = min(len(s) - 1, max(0, int(round(q * (len(s) - 1)))))
    return s[k]


def true_cell(params):
    rel = "coin" if params["mode"] == "VIG" else "sum0" + params["alphabet"]
    return CELLS.index((rel, params["lag"]))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    d = Path(a.build)
    ch = json.loads((d / "challenges.json").read_text())
    tr = json.loads((d / "truth.json").read_text())
    if ch.get("seed_kind") != "dev" or tr.get("seed_kind") != "dev":
        raise SystemExit("P34 lag-statistic power runs on development builds only")
    truths = {t["id"]: t for t in tr["truths"]}
    rows = {}
    for c in ch["challenges"]:
        t = truths[c["id"]]
        rows.setdefault(t["family"], []).append((t, stats(c["ciphertext"])))
    if "N2" not in rows or "O3" not in rows:
        raise SystemExit("the build needs N2 (reference null) and O3")

    ref = [v for _, v in rows["N2"]]
    mu = [statistics.fmean(col) for col in zip(*ref)]
    sd = [statistics.pstdev(col) or 1.0 for col in zip(*ref)]

    def z(v):
        return [(x - m) / s for x, m, s in zip(v, mu, sd)]

    cell95 = [quantile(col, 0.95) for col in zip(*[z(v) for v in ref])]
    scan = [max(z(v)) for v in ref]
    thr = {"scan95": quantile(scan, 0.95), "scan99": quantile(scan, 0.99)}

    out = {
        "schema": "p34-lagstat-v1",
        "build": {"menu": ch["menu"], "dev_seed_name": ch.get("dev_seed_name"), "counts": ch["counts"],
                  "challenges_sha256": hashlib.sha256((d / "challenges.json").read_bytes()).hexdigest()},
        "cells": [f"{r}_{L}" for r, L in CELLS],
        "null_N2": {"n": len(ref), "scan_max_z_median": statistics.median(scan), **thr},
        "o3": {}, "false_positive": {},
    }
    groups = {}
    for t, v in rows["O3"]:
        p = t["params"]
        groups.setdefault(f"{p['mode']}/{p['alphabet']}", []).append((t, v))
    groups["ALL"] = rows["O3"]
    for key in sorted(groups):
        g = groups[key]
        zt, oracle, s95, s99, argmax = [], 0, 0, 0, 0
        for t, v in g:
            zz = z(v)
            k = true_cell(t["params"])
            zt.append(zz[k])
            oracle += zz[k] >= cell95[k]
            s95 += max(zz) >= thr["scan95"]
            s99 += max(zz) >= thr["scan99"]
            argmax += max(range(len(zz)), key=zz.__getitem__) == k
        n = len(g)
        out["o3"][key] = {"n": n, "true_cell_z_median": round(statistics.median(zt), 3),
                          "oracle_cell_detect_at_null95": round(oracle / n, 3),
                          "scan_detect_at_null95": round(s95 / n, 3), "scan_detect_at_null99": round(s99 / n, 3),
                          "argmax_is_true_cell": round(argmax / n, 3)}
    for fam in sorted(rows):
        if fam in ("O3", "N2"):
            continue
        sc = [max(z(v)) for _, v in rows[fam]]
        out["false_positive"][fam] = {"n": len(sc),
                                      "scan_at_null95": round(sum(x >= thr["scan95"] for x in sc) / len(sc), 3),
                                      "scan_at_null99": round(sum(x >= thr["scan99"] for x in sc) / len(sc), 3)}
    # first-order check: O3 letters are sums of two English letters, like a running key (O1), so the index of
    # coincidence should not separate them; report median IC per family and the O3-vs-O1 AUC
    ic = {fam: [ioc(c["ciphertext"]) for c in ch["challenges"] if truths[c["id"]]["family"] == fam] for fam in rows}
    out["ic_median"] = {fam: round(statistics.median(v), 4) for fam, v in sorted(ic.items())}
    if "O1" in ic:
        wins = sum((x > y) + 0.5 * (x == y) for x in ic["O3"] for y in ic["O1"])
        out["ic_auc_O3_vs_O1"] = round(wins / (len(ic["O3"]) * len(ic["O1"])), 3)
    Path(a.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print("IC median", json.dumps(out["ic_median"]), "AUC O3 vs O1", out.get("ic_auc_O3_vs_O1"))
    print(json.dumps(out["null_N2"]))
    for k, v in out["o3"].items():
        print("O3", k, json.dumps(v))
    for k, v in out["false_positive"].items():
        print("FP", k, json.dumps(v))


if __name__ == "__main__":
    main()
