#!/usr/bin/env python3
"""R133 gate (PREREGISTRATION section 5): G0 books, G1 algebra, then 40 plants + 40 nulls through R59's frozen solver.

Usage:
  python3 -I r133/gate133.py run --raw RAW --lm LM.bin --solver RK_SOLVE --out-dir r133/holdout
  python3 -I r133/gate133.py recheck --raw RAW --out GATE.json   (recomputes GATE.json from the frozen ITEMS.json and
                                                                  RESULTS.jsonl; CI compares it byte for byte)
The solver reads only its shard files of difference letters; the synthetic truth stays in this process and ITEMS.json."""
import argparse
import hashlib
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import books133  # noqa: E402
import depth133 as D  # noqa: E402
import ref133  # noqa: E402
import run133  # noqa: E402
import sim133 as M  # noqa: E402

SEED, G1_SEED = 1330901, 1330101
N_PLANTS, N_PERM, N_INDEP = 40, 20, 20
SOURCE = ["books133.py", "depth133.py", "ref133.py", "run133.py", "sim133.py", "gate133.py", "run_target133.py",
          "evaluate133.py"]
BARS = {"G2_detected_min": 28, "G3_convention_min": 28, "G4_pair_correct": 60, "G4_plants_min": 20,
        "G5_agreement": 10, "G5_plants_min": 24, "G5_nulls_max": 1, "G7_indep_above_perm_max": 4}


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def g1_algebra():
    cells = dis = 0
    for cv in D.conventions():
        op, P, C, K = cv
        orient = -1 if op == "BEAU" else 1
        for a in D.AZ:
            for b in D.AZ:
                cells += 1
                dis += ref133.consistent_pairs(a, b, op, P, C, K) != D.predicted_pairs(a, b, C, P, orient)
    rng = random.Random(G1_SEED)
    e2e = fails = 0
    for cv in D.conventions():
        for _ in range(10):
            p4, p5, k = ("".join(rng.choice(D.AZ) for _ in range(M.N)) for _ in range(3))
            c4, c5 = D.encipher(p4, k, cv), D.encipher(p5, k, cv)
            ins = {lab: (letters, x) for lab, _, x, letters, _ in D.depth_inputs(c4, c5)}
            A, B = (p5, p4) if cv[0] == "BEAU" else (p4, p5)
            letters, x = ins[f"C{cv[2]}_X{cv[1]}"]
            e2e += 1
            fails += not (D.witness(letters, x, A, B) and D.texts_for(A, B, cv[0]) == (p4, p5)
                          and all(ref133.enc_letter(p, kk, *cv) == c for p, kk, c in zip(p4, k, c4)))
    return {"cells": cells, "disagreements": dis, "end_to_end": e2e, "end_to_end_failures": fails,
            "pass": dis == 0 and fails == 0 and cells == 24 * 676 and e2e == 240}


def evaluate(items, res, g0, g1):
    sc = M.score(items, res)
    plants = [s for s in sc if s["kind"] == "plant"]
    nulls = [s for s in sc if s["kind"] == "null"]
    perm = [s for s in nulls if s["sub"].startswith("perm_")]
    indep = [s for s in nulls if s["sub"].startswith("indep_")]
    null_max = max(s["best_total"] for s in nulls)
    perm_max = max(s["best_total"] for s in perm)
    det = sum(s["best_total"] > null_max for s in plants)
    conv = sum(s["top_label"] == s["true_label"] for s in plants)
    rec = sum(s["pair_correct"] >= BARS["G4_pair_correct"] for s in plants)
    agp = sum(s["protocol_agreement"] >= BARS["G5_agreement"] for s in plants)
    agn = sum(s["protocol_agreement"] >= BARS["G5_agreement"] for s in nulls)
    wit_bad = sum(not s["witnesses_ok"] for s in sc)
    above = sum(s["best_total"] > perm_max for s in indep)
    g = {
        "round": "R133", "status": "COMPLETE", "seed": SEED, "g1_seed": G1_SEED,
        "counts": {"plants": len(plants), "perm_nulls": len(perm), "indep_nulls": len(indep)},
        "bars": BARS,
        "G0_books": g0, "G1_algebra": g1,
        "G2_detection": {"null_max": null_max, "detected": det, "pass": det >= BARS["G2_detected_min"]},
        "G3_convention": {"identified": conv, "pass": conv >= BARS["G3_convention_min"]},
        "G4_recovery": {"plants_ge_60": rec, "median_pair_correct": sorted(s["pair_correct"] for s in plants)[20],
                        "pass": rec >= BARS["G4_plants_min"]},
        "G5_agreement": {"plants_ge_10": agp, "nulls_ge_10": agn, "null_max": max(s["protocol_agreement"] for s in nulls),
                         "pass": agp >= BARS["G5_plants_min"] and agn <= BARS["G5_nulls_max"]},
        "G6_witnesses": {"runs": 4 * len(sc), "items_with_invalid": wit_bad, "pass": wit_bad == 0},
        "G7_calibration": {"perm_null_max": perm_max, "indep_above_perm_max": above,
                           "pass": above <= BARS["G7_indep_above_perm_max"]},
        "per_item": sc,
        "source_sha256": {f: sha_bytes((HERE / f).read_bytes()) for f in SOURCE},
        "solver_source_sha256": sha_bytes((ROOT / "r59/blind/rk_solve.cpp").read_bytes()),
        "solver_params": run133.PARAMS,
    }
    keys = ["G0_books", "G1_algebra", "G2_detection", "G3_convention", "G4_recovery", "G5_agreement", "G6_witnesses",
            "G7_calibration"]
    g["gate_verdict"] = "GO" if all(g[k]["pass"] for k in keys) else "NO-GO"
    return g


def dump(obj):
    return json.dumps(obj, indent=1, sort_keys=True) + "\n"


def run(a):
    out = a.out_dir
    if (out / "GATE.json").exists() or (out / "solver_runs").exists():
        raise SystemExit("gate outputs already exist; no overwrite or retry")
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    run133.check_lm(a.lm)
    texts, g0 = books133.load(a.raw)
    print("G0", g0["pass"], flush=True)
    g1 = g1_algebra()
    print("G1", g1["pass"], g1["disagreements"], g1["end_to_end_failures"], round(time.time() - t0, 1), "s", flush=True)
    items = M.make_items(random.Random(SEED), texts["A"], texts["B"], texts["KEY"], N_PLANTS, N_PERM, N_INDEP)
    (out / "ITEMS.json").write_text(dump(items))
    rows = M.solver_rows(items)
    print("solver rows", len(rows), flush=True)
    t1 = time.time()
    res = run133.run_rows(rows, out / "solver_runs", a.solver, a.lm)
    print("solver", round(time.time() - t1, 1), "s", flush=True)
    (out / "RESULTS.jsonl").write_text("".join(json.dumps(res[r[0]], sort_keys=True) + "\n" for r in rows))
    g = evaluate(items, res, g0, g1)
    (out / "GATE.json").write_text(dump(g))
    (out / "RUN_RECORD.json").write_text(dump({
        "solver_binary_sha256": run133.sha(a.solver), "lm_sha256": run133.sha(a.lm),
        "words_sha256": run133.sha(run133.WORDS), "solver_seconds": round(time.time() - t1, 1)}))
    for k in ("G2_detection", "G3_convention", "G4_recovery", "G5_agreement", "G6_witnesses", "G7_calibration"):
        print(k, {x: y for x, y in g[k].items()}, flush=True)
    print("GATE", g["gate_verdict"], round(time.time() - t0, 1), "s", flush=True)


def recheck(a):
    hold = HERE / "holdout"
    items = json.loads((hold / "ITEMS.json").read_text())
    for it in items:
        it["conv"] = tuple(it["conv"])
    res = {}
    for line in (hold / "RESULTS.jsonl").read_text().splitlines():
        j = json.loads(line)
        res[j["id"]] = j
    _, g0 = books133.load(a.raw)
    g = evaluate(items, res, g0, g1_algebra())
    a.out.write_text(dump(g))
    print("R133 gate recomputed:", g["gate_verdict"])


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--raw", type=Path, required=True)
    r.add_argument("--lm", type=Path, required=True)
    r.add_argument("--solver", type=Path, required=True)
    r.add_argument("--out-dir", type=Path, required=True)
    c = sub.add_parser("recheck")
    c.add_argument("--raw", type=Path, required=True)
    c.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    run(a) if a.cmd == "run" else recheck(a)


if __name__ == "__main__":
    main()
