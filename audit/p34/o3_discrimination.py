#!/usr/bin/env python3
"""P34-B scorer (synthetic only): does the frozen P33 solver name O3 only when the ciphertext is O3?

Input: evaluation.json written by audit/p33/evaluate.py for a DEVELOPMENT build answered by the frozen solver
(audit/p33/solver/run_frozen.py, p33-solver-v2, CAL.json, c* 0.50). Reads no K4 file.

Measures (DESIGN.md section 4; thresholds registered there before the P34-B build existed):
  G1  O3 named with confidence >= c* on a negative (N1, N2, N3, O1, O2):            at most 2 of the negatives
  G2  ... of which on an English-key confuser (O1, O2):                                at most 1
  G3  O3 named with confidence >= c* on a documented-family ciphertext (D1-D4):      at most 1
  G4  O3 confident top-1 on O3 challenges:                                            at least 80%
  G5  exact (or accepted spelling) within the confident correct O3 answers:          at least 50%
  GO when G1-G5 all hold. Clopper-Pearson one-sided 95% upper bounds are reported for every false-label rate.

Per book: with --truth (the build's clear truth.json), O3 identifications and O3 false labels are also broken down by
the plaintext's source book (challenges within a book are correlated, DESIGN.md section 4).

Usage: python3 -I audit/p34/o3_discrimination.py EVALUATION.json [--truth TRUTH.json] --out RESULT.json
"""
import argparse
import json
import math
from pathlib import Path

NEG = ("N1", "N2", "N3", "O1", "O2")
ENGLISH_KEY = ("O1", "O2")
DOC = ("D1", "D2", "D3", "D4")
REGISTERED = {"G1_max": 2, "G2_max": 1, "G3_max": 1, "G4_min": 0.80, "G5_min": 0.50,
              "min_n": {"O3": 200, "N1": 200, "N2": 200, "N3": 200, "O1": 200, "O2": 200,
                        "D1": 50, "D2": 50, "D3": 50, "D4": 50}}


def cp_upper(k, n, alpha=0.05):
    """One-sided upper Clopper-Pearson bound by bisection on the binomial tail."""
    if n == 0:
        return 1.0
    if k >= n:
        return 1.0

    def tail(p):  # P(X <= k | n, p)
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if tail(mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("evaluation")
    ap.add_argument("--truth")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    ev = json.loads(Path(a.evaluation).read_text())
    e = ev["evaluation"]
    c_star = e["c_star"]
    rows = e["rows"]
    by = {}
    for r in rows:
        by.setdefault(r["family"], []).append(r)

    def o3_conf(r):
        return r["label"] == "O3" and r["confidence"] >= c_star

    out = {"schema": "p34-o3-discrimination-v1", "c_star": c_star, "registered": REGISTERED,
           "answers_solver": ev.get("answers_solver"), "menu": ev.get("menu"),
           "seed_commitment": ev.get("seed_commitment"), "counts": {f: len(v) for f, v in sorted(by.items())},
           "o3_named_confidently": {}, "any_family_confidently_false": {}}
    for f in sorted(by):
        if f == "O3":
            continue
        k = sum(o3_conf(r) for r in by[f])
        out["o3_named_confidently"][f] = {"k": k, "n": len(by[f]), "cp95_upper": round(cp_upper(k, len(by[f])), 5),
                                          "ids": [r["id"] for r in by[f] if o3_conf(r)]}
        if f in NEG:
            kk = sum(r.get("confident_wrong", False) for r in by[f])
            out["any_family_confidently_false"][f] = {"k": kk, "n": len(by[f])}

    def total(fams):
        k = sum(out["o3_named_confidently"].get(f, {}).get("k", 0) for f in fams)
        n = sum(out["o3_named_confidently"].get(f, {}).get("n", 0) for f in fams)
        return {"k": k, "n": n, "cp95_upper": round(cp_upper(k, n), 5)}

    g1, g2, g3 = total(NEG), total(ENGLISH_KEY), total(DOC)
    o3 = by.get("O3", [])
    top1 = [r for r in o3 if r["label"] == "O3" and r["confidence"] >= c_star]
    exact = [r for r in top1 if r.get("exact")]
    g4 = {"k": len(top1), "n": len(o3), "rate": len(top1) / len(o3) if o3 else 0.0}
    g5 = {"k": len(exact), "n": len(top1), "rate": len(exact) / len(top1) if top1 else 0.0}
    sizes_ok = all(out["counts"].get(f, 0) >= n for f, n in REGISTERED["min_n"].items())
    out["G"] = {
        "G1_o3_false_on_negatives": dict(g1, ok=g1["k"] <= REGISTERED["G1_max"]),
        "G2_o3_false_on_english_key": dict(g2, ok=g2["k"] <= REGISTERED["G2_max"]),
        "G3_o3_false_on_documented": dict(g3, ok=g3["k"] <= REGISTERED["G3_max"]),
        "G4_o3_confident_top1": dict(g4, ok=g4["rate"] >= REGISTERED["G4_min"]),
        "G5_o3_exact_within_top1": dict(g5, ok=g5["rate"] >= REGISTERED["G5_min"]),
        "sizes_ok": sizes_ok,
    }
    if a.truth:
        doc = {t["id"]: (t.get("source") or {}).get("doc", "none") for t in json.loads(Path(a.truth).read_text())["truths"]}
        pb = {}
        for r in rows:
            d = pb.setdefault(doc[r["id"]], {"o3_n": 0, "o3_confident_top1": 0, "other_n": 0, "o3_named_on_other": 0})
            if r["family"] == "O3":
                d["o3_n"] += 1
                d["o3_confident_top1"] += o3_conf(r)
            else:
                d["other_n"] += 1
                d["o3_named_on_other"] += o3_conf(r)
        out["per_book"] = dict(sorted(pb.items()))
    out["GO"] = sizes_ok and all(v["ok"] for k, v in out["G"].items() if k != "sizes_ok")
    Path(a.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    for k, v in out["G"].items():
        print(k, json.dumps(v))
    print("GO" if out["GO"] else "NO GO")


if __name__ == "__main__":
    main()
