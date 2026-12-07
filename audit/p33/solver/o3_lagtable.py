#!/usr/bin/env python3
"""P33 pilot, O3 lag table for the v2 solver (exact quadgram DP + order-6 beam). Synthetic only; no K4 file is read.

For each lag L and `reps` development windows (dev pool, public seed P33_DEV_SEED_O3ID, the same draws as
o3_identifiability.py), the plaintext is enciphered with a plaintext autokey (primer = L letters of dictionary words,
alphabet AZ or KA, VIG/VARB/BEAU). The solver's two stages are then run for the TRUE alphabet and mode only, so the
table isolates search and objective from configuration choice (the development sets measure the full blind solver):
  dp_exact     stage 1 (exact quadgram DP + quadgram polish) recovers all 97 letters
  dp_above     stage 1's text scores at least as high as the truth under the quadgram objective while being wrong
               (the quadgram objective, not the search, is at fault)
  v2_exact     stage 2 (order-6 beam + DP optimum, each polished under the order-6 model) recovers all 97 letters
  v2_above     stage 2's text is wrong but scores at least as high as the truth under the order-6 model
               (NOT IDENTIFIABLE with this model at this lag; otherwise a miss is a search failure)

  OMP_NUM_THREADS=1 python3 -I audit/p33/solver/o3_lagtable.py DEV_POOL_DIR R59_LM6.bin OUT.json [reps=8]
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "p32"))
import builder as B  # noqa: E402
import grammar as G  # noqa: E402
import lm33 as L  # noqa: E402
import sealing as S  # noqa: E402
import solve33 as V  # noqa: E402


def main():
    pool = B.Pool(B.load_pool(sys.argv[1]))
    if not L.lm6_sha_ok(sys.argv[2]):
        raise SystemExit("order-6 model does not match r59/blind/LM_SHA256")
    lm = L.LM6(sys.argv[2])
    reps = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    words = B.keyword_list()
    out = []
    for lag in list(range(24, 34)) + list(range(36, 73, 4)):
        rows = []
        for r in range(reps):
            rng = S.DRBG(S.dev_seed("P33_DEV_SEED_O3ID"), f"{lag}/{r}")
            _, _, pt = pool.window(rng, 97)
            a = rng.choice(("AZ", "KA"))
            mode = rng.choice(V.MODES)
            primer = B.phrase(rng, words, lag)
            alpha = L.ALPHS[a]
            ct, _ = G.Workflow("o3", [G.Tableau(G.Autokey(primer, "pt"), alpha, alpha, alpha, mode)]).encrypt(pt)
            c, p = L.to_int(ct), L.to_int(pt)
            n = len(c)
            idx = np.arange(n)
            P_all, K_all = V.autokey_tables(c, alpha, mode, lag)
            truth_u = p[:lag]
            q_truth = float(L.qscore(p) + L.qscore(L.to_int(primer)))
            lm_truth = float(V.lm_total(P_all, K_all, lag, truth_u[None], lm)[0])
            _, u0 = V.chain_dp(P_all, K_all, lag)
            q1, u1, t1 = V.climb(P_all, idx % lag, lag, extra=(K_all, np.arange(lag)), init=u0)
            U, _ = V.lm_beam(P_all, K_all, lag, lm, 20000)
            best = max((V.lm_polish(P_all, K_all, lag, s, lm) for s in (u1, U[0])), key=lambda x: x[0])
            t2 = P_all[best[1][idx % lag], idx]
            rows.append({"dp": int((t1 == p).sum()), "dp_above": bool((t1 != p).any() and q1 >= q_truth - 1e-6),
                         "v2": int((t2 == p).sum()), "v2_above": bool((t2 != p).any() and best[0] >= lm_truth - 1e-6)})
        summ = {"lag": lag, "n": reps,
                "dp_exact": sum(x["dp"] == 97 for x in rows), "dp_above": sum(x["dp_above"] for x in rows),
                "dp_median": sorted(x["dp"] for x in rows)[reps // 2],
                "v2_exact": sum(x["v2"] == 97 for x in rows), "v2_above": sum(x["v2_above"] for x in rows),
                "v2_median": sorted(x["v2"] for x in rows)[reps // 2]}
        out.append(summ)
        print(json.dumps(summ), flush=True)
    Path(sys.argv[3]).write_text(json.dumps({"schema": "p33-o3-lagtable-v2", "reps": reps, "rows": out}, indent=1) + "\n")


if __name__ == "__main__":
    main()
