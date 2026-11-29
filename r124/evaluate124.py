#!/usr/bin/env python3
"""R124 evaluation (PREREGISTRATION section 5): bars 1-5 from the frozen Phase 1 calibration, arm C and arm F;
mask J reported only. Usage: python3 -I r124/evaluate124.py OUT.json"""
import json
import sys
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
KINDS = ("U", "G", "H", "J")


def binom_cdf(k, n, p):
    return sum(comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k + 1))


def clopper_pearson(k, n, a=0.05):
    def bis(f, lo, hi):
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo + hi) / 2
    lo = 0.0 if k == 0 else bis(lambda p: 1 - binom_cdf(k - 1, n, p) < a / 2, 0.0, 1.0)
    hi = 1.0 if k == n else bis(lambda p: binom_cdf(k, n, p) > a / 2, 0.0, 1.0)
    return [round(lo, 4), round(hi, 4)]


def sign_p(x, y):
    n, m = x + y, min(x, y)
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, j) for j in range(m + 1)) / 2 ** n)


def counts(rows, key):
    n = len(rows)
    out = {"plants": n}
    for lab, t in (("exact", 97), ("ge95", 95), ("ge90", 90)):
        k = sum(key(r) >= t for r in rows)
        out[lab] = k
        out[lab + "_ci95"] = clopper_pearson(k, n) if n else None
    return out


def s105(r):
    return r["srchA"]["letters"] if r["srchA"]["witness_ok"] else 0


def s123(r):
    return r["letters"]


def main():
    out = Path(sys.argv[1])
    cal = json.loads((HERE / "calib/CALIBRATION.json").read_text())
    rc = json.loads((HERE / "armc/RESULTS.json").read_text())["rows"]
    arm = {}
    for k in KINDS:
        rk = [r for r in rc if r["form"] == k]
        a = sum(s123(r) >= 90 and s105(r) < 90 for r in rk)
        b = sum(s105(r) >= 90 and s123(r) < 90 for r in rk)
        arm[k] = {"S105": counts(rk, s105), "S123": counts(rk, s123),
                  "paired_ge90": {"S123_only": a, "S105_only": b, "sign_p": sign_p(a, b)},
                  "picked_B": sum(r["pick"] == "B" for r in rk), "no_witness": sum(r["pick"] is None for r in rk),
                  "lost_S105": {}, "lost_B": {},
                  "per_book_S123_ge90": {bk: sum(s123(r) >= 90 for r in rk if r["book"] == bk)
                                         for bk in sorted({r["book"] for r in rc})}}
        for r in rk:
            for lab, side in (("lost_S105", "srchA"), ("lost_B", "srchB")):
                la = r[side].get("lost_at")
                if la:
                    arm[k][lab][la] = arm[k][lab].get(la, 0) + 1
    g = lambda k, s: arm[k][s]["ge90"]  # noqa: E731
    bars = {
        "1_U": g("U", "S123") >= 42 and g("U", "S123") >= g("U", "S105") - 3,
        "2_G": g("G", "S123") >= max(24, g("G", "S105") + 15),
        "3_H": g("H", "S123") >= max(18, g("H", "S105") + 10),
        "4_per_book": all(arm["U"]["per_book_S123_ge90"][bk] >= 12 and arm["G"]["per_book_S123_ge90"][bk] >= 5
                          for bk in arm["U"]["per_book_S123_ge90"]),
    }
    armf = None
    if cal["verdict"] == "CALIBRATED" and (HERE / "armf/RESULTS.json").exists():
        rf = json.loads((HERE / "armf/RESULTS.json").read_text())["rows"]
        pl = [r for r in rf if r["kind"] == "plant"]
        nu = [r for r in rf if r["kind"] != "plant"]
        rec = [r for r in pl if r.get("top_letters", 0) >= 90]
        armf = {"theta": cal["theta"], "right_cell": sum(r["right_cell"] for r in pl),
                "recovered_top_ge90": len(rec), "recovered_accepted": sum(r["accepted"] for r in rec),
                "plants_accepted": sum(r["accepted"] for r in pl), "nulls_accepted": sum(r["accepted"] for r in nu),
                "plant_T": sorted(r["T"] for r in pl), "null_T_max": max(r["T"] for r in nu),
                "witness_failures": sum(r["witness_failures"] for r in rf)}
        bars["5_F"] = (armf["right_cell"] >= 8 and armf["nulls_accepted"] == 0
                       and armf["recovered_accepted"] == armf["recovered_top_ge90"])
    else:
        bars["5_F"] = False
    verdict = "VALIDATED" if all(bars.values()) else "NOT_VALIDATED"
    ck = ("verdict", "theta", "R_min", "N_max", "plants_recovered", "right_cell")
    rep = {"round": "R124", "calibration": {k: cal[k] for k in ck},
           "arm_C": arm, "arm_F": armf, "bars": bars, "failed_bars": [b for b, v in bars.items() if not v],
           "verdict": verdict}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"bars": bars, "verdict": verdict,
                      "ge90": {k: (g(k, "S105"), g(k, "S123")) for k in KINDS}, "arm_F": armf and {
                          k: armf[k] for k in ("theta", "right_cell", "nulls_accepted", "recovered_top_ge90",
                                               "recovered_accepted")}}))


if __name__ == "__main__":
    main()
