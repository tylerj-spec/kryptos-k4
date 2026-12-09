#!/usr/bin/env python3
"""P37 step 1: clue-free lag scope for plaintext autokey at 97 letters (synthetic; no K4 file is read).

For each lag L in the registered range and `reps` development windows (public seed P37_DEV_SEED_LAGSCOPE), the
plaintext is enciphered with a plaintext autokey exactly as P33's O3 (primer = L letters of dictionary words,
alphabet AZ or KA, mode VIG/VARB/BEAU). The frozen P33 v2 O3 search (exact chain DP, then order-6 beam and polish) is
run with the TRUE alphabet and mode given, as in audit/p33/solver/o3_lagtable.py, which this script generalises to any
lag list. It imports the frozen solver modules read-only and changes none of them.

  exact  stage 2 recovers all 97 letters
  above  stage 2's text is wrong but scores at least as high as the truth under the order-6 model (not identifiable)

Usage: OMP_NUM_THREADS=1 python3 -I audit/p37/lagscope.py POOL_DIR LM6.bin OUT.json --lags 1-48 --reps 16 [--procs 4]
"""
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "audit" / "p33" / "solver", ROOT / "audit" / "p33", ROOT / "audit" / "p32"):
    sys.path.insert(0, str(p))
import builder as B  # noqa: E402
import grammar as G  # noqa: E402
import lm33 as L  # noqa: E402
import sealing as S  # noqa: E402
import solve33 as V  # noqa: E402

SEED_NAME = "P37_DEV_SEED_LAGSCOPE"
_CTX = {}


def _init(pool_dir, lm_path, seed_name):
    _CTX["seed"] = seed_name
    _CTX["pool"] = B.Pool(B.load_pool(Path(pool_dir)))
    _CTX["lm"] = L.LM6(lm_path)
    _CTX["words"] = B.keyword_list()


def one(job):
    lag, r = job
    pool, lm, words = _CTX["pool"], _CTX["lm"], _CTX["words"]
    rng = S.DRBG(S.dev_seed(_CTX["seed"]), f"{lag}/{r}")
    _, _, pt = pool.window(rng, 97)
    a = rng.choice(("AZ", "KA"))
    mode = rng.choice(V.MODES)
    primer = B.phrase(rng, words, lag)
    alpha = L.ALPHS[a]
    ct, _ = G.Workflow("o3", [G.Tableau(G.Autokey(primer, "pt"), alpha, alpha, alpha, mode)]).encrypt(pt)
    c, p = L.to_int(ct), L.to_int(pt)
    idx = np.arange(len(c))
    P_all, K_all = V.autokey_tables(c, alpha, mode, lag)
    lm_truth = float(V.lm_total(P_all, K_all, lag, p[:lag][None], lm)[0])
    U, _ = V.lm_beam(P_all, K_all, lag, lm, 20000)
    starts = [U[0]]
    if lag >= 6:   # the frozen exact chain DP needs at least six classes; below that the beam is used alone
        _, u0 = V.chain_dp(P_all, K_all, lag)
        _, u1, _ = V.climb(P_all, idx % lag, lag, extra=(K_all, np.arange(lag)), init=u0)
        starts.append(u1)
    best = max((V.lm_polish(P_all, K_all, lag, s, lm) for s in starts), key=lambda x: x[0])
    t2 = P_all[best[1][idx % lag], idx]
    return {"lag": lag, "rep": r, "alphabet": a, "mode": mode, "letters": int((t2 == p).sum()),
            "above": bool((t2 != p).any() and best[0] >= lm_truth - 1e-6)}


def parse_lags(text):
    out = []
    for part in text.split(","):
        lo, _, hi = part.partition("-")
        out += list(range(int(lo), int(hi or lo) + 1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pool")
    ap.add_argument("lm6")
    ap.add_argument("out")
    ap.add_argument("--lags", default="1-48")
    ap.add_argument("--reps", type=int, default=16)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--seed-name", default=SEED_NAME)   # the registered run uses the default
    a = ap.parse_args()
    if not L.lm6_sha_ok(a.lm6):
        raise SystemExit("order-6 model does not match r59/blind/LM_SHA256")
    jobs = [(lag, r) for lag in parse_lags(a.lags) for r in range(a.reps)]
    with ProcessPoolExecutor(a.procs, initializer=_init, initargs=(a.pool, a.lm6, a.seed_name)) as ex:
        rows = list(ex.map(one, jobs))
    summ = []
    for lag in parse_lags(a.lags):
        rs = [x for x in rows if x["lag"] == lag]
        summ.append({"lag": lag, "n": len(rs), "exact": sum(x["letters"] == 97 for x in rs),
                     "above": sum(x["above"] for x in rs), "median_letters": sorted(x["letters"] for x in rs)[len(rs) // 2]})
        print(json.dumps(summ[-1]), flush=True)
    Path(a.out).write_text(json.dumps({"schema": "p37-lagscope-v1", "seed": a.seed_name, "reps": a.reps,
                                       "summary": summ, "rows": rows}, indent=1) + "\n")


if __name__ == "__main__":
    main()
