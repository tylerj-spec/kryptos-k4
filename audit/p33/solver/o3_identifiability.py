#!/usr/bin/env python3
"""P33 pilot: is the plaintext-autokey family (O3) identifiable at 97 letters, lag by lag? Synthetic only.

For each lag L and each of `reps` development windows (dev pool, public seed), the plaintext is enciphered with a
plaintext autokey (primer = L letters of dictionary words, alphabet AZ or KA, VIG/VARB/BEAU). Then, with the solver's
objective (quadgram score of the plaintext plus the primer):
  from_truth   coordinate ascent started AT the true chain values: letters still correct when it stops
  truth_stable the truth is a local optimum (ascent from it changes nothing)
  beaten       the optimum reached from the truth scores higher than the truth (the objective prefers a wrong text)
  blind        letters correct from the solver's own starts (unigram + restarts), i.e. what the solver achieves
A family is identifiable with this objective only where the truth is stable and not beaten.

  OMP_NUM_THREADS=1 python3 -I audit/p33/solver/o3_identifiability.py DEV_POOL_DIR OUT.json [reps=8]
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
    reps = int(sys.argv[3]) if len(sys.argv) > 3 else 8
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
            P_all, K_all = V.autokey_tables(c, alpha, mode, lag)
            cls, kcls = np.arange(97) % lag, np.arange(lag)
            extra = (K_all, kcls)
            truth_score = float(L.qscore(p) + L.qscore(L.to_int(primer)))
            sc, u, text = V.climb(P_all, cls, lag, extra=extra, init=p[:lag])
            best = None
            for k in range(9):
                init = None if k == 0 else np.random.default_rng(1000 * lag + 10 * r + k).integers(0, 26, lag)
                res = V.climb(P_all, cls, lag, extra=extra, init=init)
                if best is None or res[0] > best[0]:
                    best = res
            rows.append({"from_truth": int((text == p).sum()), "truth_stable": bool((u == p[:lag]).all()),
                         "beaten": bool(sc > truth_score + 1e-6), "blind": int((best[2] == p).sum()),
                         "blind_beats_truth": bool(best[0] > truth_score + 1e-6)})
        summ = {"lag": lag, "n": reps, "truth_stable": sum(x["truth_stable"] for x in rows),
                "beaten": sum(x["beaten"] for x in rows), "median_from_truth": sorted(x["from_truth"] for x in rows)[reps // 2],
                "blind_exact": sum(x["blind"] == 97 for x in rows),
                "median_blind": sorted(x["blind"] for x in rows)[reps // 2],
                "blind_beats_truth": sum(x["blind_beats_truth"] for x in rows)}
        out.append(summ)
        print(json.dumps(summ), flush=True)
    Path(sys.argv[2]).write_text(json.dumps({"schema": "p33-o3-identifiability-v1", "rows": out}, indent=1) + "\n")


if __name__ == "__main__":
    main()
