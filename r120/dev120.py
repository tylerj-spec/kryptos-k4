#!/usr/bin/env python3
"""R120 Phase 1 (PREREGISTRATION section 3): one development configuration on the 80 registered dev plants
(40 windows from Tom Sawyer and the Carter first half x forms U and G), paired by plant seed across configurations.
Synthetic only (no K4 input).
Usage: python3 -I r120/dev120.py --config ID [--w W] [--k3 K --r4 R] [--polish] OUT.json"""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "r118"), str(ROOT / "r114"), str(ROOT / "r111"), str(ROOT / "r105"),
                str(ROOT / "r100")]
import masks118 as M  # noqa: E402
import run114 as R114  # noqa: E402
import cells111 as C  # noqa: E402
import solve105 as S  # noqa: E402
import solve120 as S2  # noqa: E402
import autokey100 as AK  # noqa: E402

SEED_PLANTS, SEED_SOLVER, WORKERS = 1200901, 1200902, 3
AZ = S.AZ
CLUE_WORDS = ("EASTNORTHEAST", "NORTHEAST", "BERLIN", "CLOCK")
FORMS = ("U", "G")
CARTER = ROOT / "r33/data/source_carter_mace_1923_google_ocr.txt"
SOURCES = ("tables120.py", "solve120.py", "dev120.py", "select120.py", "calib120.py")


def dev_tokens():
    ts = M.tokens((HERE / "data/dev_tom_sawyer_body.txt").read_text())
    ct = M.tokens(CARTER.read_text(errors="ignore"))
    total = sum(len(t) for t in ct if t != ".")
    acc, cut = 0, None
    for i, t in enumerate(ct):
        if t != ".":
            acc += len(t)
        if acc >= total // 2:
            cut = i
            break
    return ts, ct[:cut]


def window_forms(rng, toks):
    while True:
        s = rng.randrange(0, len(toks) - 200)
        e = s
        while e < len(toks) and min(len(M.form(toks[s:e], k)) for k in FORMS) < 97:
            e += 1
        forms = {k: M.form(toks[s:e], k)[:97] for k in FORMS}
        if all(len(v) == 97 for v in forms.values()) and not any(w in v for v in forms.values() for w in CLUE_WORDS):
            return forms


def plants():
    ts, cf = dev_tokens()
    rng = random.Random(SEED_PLANTS)
    out = []
    for (b, L, sig) in C.CELLS:
        for src, toks in (("tom_sawyer", ts), ("carter_first_half", cf)):
            forms = window_forms(rng, toks)
            s1, s2 = rng.choice([sp for sp in R114.SIGN_PAIRS if -sp[0] * sp[1] == sig])
            A = "".join(rng.sample(AZ, 26))
            c = rng.randrange(26)
            primer = [rng.randrange(26) for _ in range(L)]
            for k in FORMS:
                out.append({"source": src, "form": k, "B": b, "L": L, "sigma": sig, "signs": [s1, s2], "A": A,
                            "c": c, "pt": forms[k], "ct": AK.encrypt(forms[k], A, C.B_LIST[b], "A", L, s1, s2, c,
                                                                    primer)})
    return out


CFG = {}
TABLE = None


def solve_one(job):
    i, p = job
    B = C.B_LIST[p["B"]]
    s1, s2 = p["signs"]
    srng = random.Random(SEED_SOLVER * 1000 + i)
    tr = {"z0": S.gauge_truth(p["A"], p["c"], s1, s2, p["L"], p["pt"])}
    if CFG["config"] == "V1":
        o = S.solve(p["ct"], B, p["L"], s1, s2, srng, trace=tr)
        k3, true_score = S.K_STAGE3, S.qs([AZ.index(ch) for ch in p["pt"]])
    else:
        o = S2.solve(p["ct"], B, p["L"], s1, s2, srng, TABLE, k3=CFG["k3"], r4=CFG["r4"], do_polish=CFG["polish"],
                     trace=tr)
        k3 = CFG["k3"]
        true_score = int(S2.score_rows(TABLE, np.array([[AZ.index(ch) for ch in p["pt"]]]))[0]) / S2.SCALE
    ok, primer = R114.witness(p["ct"], o["plaintext"], o["A"], B, p["L"], s1, s2, o["c"])
    n = sum(a == b for a, b in zip(o["plaintext"], p["pt"]))
    if ok and n >= 90:
        lost = None
    elif tr["stage1_rank"] is None:
        lost = "stage1"
    elif tr["stage2_rank"] >= S.K_STAGE2:
        lost = "stage2"
    elif tr["stage3_rank"] >= k3:
        lost = "stage3"
    else:
        lost = "scorer" if true_score <= o["score"] else "annealer"
    return {"plant": i, "source": p["source"], "form": p["form"], "B": p["B"], "L": p["L"], "sigma": p["sigma"],
            "letters": n, "witness_ok": ok, "primer": primer, "A_out": o["A"], "c_out": o["c"],
            "score": o["score"], "true_score": true_score, "ge90": ok and n >= 90, "exact": ok and n == 97,
            "lost_at": lost}


def main():
    import multiprocessing as mp
    global TABLE
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--w", type=float)
    ap.add_argument("--k3", type=int, default=10)
    ap.add_argument("--r4", type=int, default=6)
    ap.add_argument("--polish", action="store_true")
    ap.add_argument("out", type=Path)
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit("REFUSED: output exists; no overwrite or retry")
    if a.config != "V1" and a.k3 * a.r4 != 60:
        raise SystemExit("REFUSED: K3 * R4 must be 60 (S105's stage-4 cost)")
    CFG.update({"config": a.config, "w": a.w, "k3": a.k3, "r4": a.r4, "polish": a.polish})
    if a.config != "V1":
        qp, qf = S2.load_tables()
        TABLE = qp if a.w is None else S2.combined_table(qp, qf, a.w)
    t0w = time.time()
    ps = plants()
    with mp.get_context("fork").Pool(WORKERS) as pool:
        rows = list(pool.imap(solve_one, list(enumerate(ps))))
    summ = {}
    for k in FORMS:
        rk = [r for r in rows if r["form"] == k]
        lost = {}
        for r in rk:
            if r["lost_at"]:
                lost[r["lost_at"]] = lost.get(r["lost_at"], 0) + 1
        summ[k] = {"plants": len(rk), "ge90": sum(r["ge90"] for r in rk), "exact": sum(r["exact"] for r in rk),
                   "witness_failures": sum(not r["witness_ok"] for r in rk), "lost_at": lost,
                   "median_letters": sorted(r["letters"] for r in rk)[len(rk) // 2 - 1:len(rk) // 2 + 1]}
    rep = {"round": "R120", "config": CFG, "seeds": {"plants": SEED_PLANTS, "solver": SEED_SOLVER},
           "summary": summ, "dev_score": summ["U"]["exact"] + summ["G"]["ge90"], "rows": rows,
           "wall_s": round(time.time() - t0w, 2),
           "source_sha256": {s: hashlib.sha256((HERE / s).read_bytes()).hexdigest() for s in SOURCES
                             if (HERE / s).exists()}}
    a.out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"config": CFG, "summary": summ, "dev_score": rep["dev_score"]}))


if __name__ == "__main__":
    main()
