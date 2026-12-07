#!/usr/bin/env python3
"""P33 solver unit tests (synthetic; the plaintexts are windows of the public K1-K3 plaintext, never K4 data).

  1. lm33.qscore equals a scalar loop; LM6 reads a tiny synthetic model file and equals a scalar loop.
  2. O3 chain DP on plaintext-autokey windows (lags 24 and 30, AZ and KA, VIG/VARB/BEAU):
     its reported score equals the objective recomputed from its class values; no single class change improves it
     (it is at least a local optimum); it scores at least as high as the truth (so a miss can only be the
     objective's fault, never the search's); and it recovers most windows exactly with quadgrams alone (the
     order-6 model, not available in CI, fixes most of the rest; PILOT.md).
  3. D1 periodic and D2 two-turn solvers recover a window exactly.
  4. The chain-aware beam under a model returns hypotheses in descending score order with scores that equal the
     recomputed model score.
Needs numpy and k4kit/data/quad_log10.f32 (both in CI). R59's 1.3 GB model is not needed.
"""
import itertools
import struct
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "p32"))
import grammar as G  # noqa: E402
import lm33 as L  # noqa: E402
import solve33 as V  # noqa: E402

FAILS = []
PT = (ROOT / "k4kit" / "data" / "k1k3_plaintext.txt").read_text().strip()


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


def objective(P_all, K_all, m, u):
    n = P_all.shape[1]
    idx = np.arange(n)
    return float(L.qscore(P_all[u[idx % m], idx]) + L.qscore(K_all[u, np.arange(m)]))


def main():
    x = L.to_int(PT[:40])
    slow = sum(L.Q[((x[i] * 26 + x[i + 1]) * 26 + x[i + 2]) * 26 + x[i + 3]] for i in range(len(x) - 3))
    check("qscore equals the scalar loop", abs(float(L.qscore(x)) - slow) < 1e-9)

    with tempfile.TemporaryDirectory() as tmp:          # tiny order-3 model in R59's file format
        rng = np.random.default_rng(1)
        tabs = [rng.normal(size=26 ** k).astype(np.float32) for k in (1, 2, 3)]
        f = Path(tmp) / "lm3.bin"
        f.write_bytes(b"R59LM" + bytes([3]) + b"\0\0" + b"".join(t.tobytes() for t in tabs))
        lm = L.LM6(f)
        s = L.to_int("THEQUICKBROWNFOX")
        ref = 0.0
        for i in range(len(s)):
            k = min(i, 2)
            idx = 0
            for j in range(i - k, i + 1):
                idx = idx * 26 + int(s[j])
            ref += float(tabs[k][idx])
        check("LM6 reader equals the scalar loop on a synthetic order-3 file", abs(float(lm.score(s)) - ref) < 1e-4)

        # 2. O3 chain DP
        cases = list(itertools.product((24, 30), ("AZ", "KA"), V.MODES))[::2]
        exact = 0
        for k, (lag, a, mode) in enumerate(cases):
            pt = PT[40 * k:40 * k + 97]
            primer = PT[500 + 7 * k:500 + 7 * k + lag]
            alpha = L.ALPHS[a]
            ct, _ = G.Workflow("o3", [G.Tableau(G.Autokey(primer, "pt"), alpha, alpha, alpha, mode)]).encrypt(pt)
            P_all, K_all = V.autokey_tables(L.to_int(ct), alpha, mode, lag)
            sc, u = V.chain_dp(P_all, K_all, lag)
            consistent = abs(sc - objective(P_all, K_all, lag, u)) < 1e-2
            local = True
            for c in range(lag):
                for v in range(26):
                    w = u.copy()
                    w[c] = v
                    if objective(P_all, K_all, lag, w) > sc + 1e-3:
                        local = False
            truth = L.to_int(pt)[:lag]
            n = P_all.shape[1]
            text = L.to_str(P_all[u[np.arange(n) % lag], np.arange(n)])
            above = sc >= objective(P_all, K_all, lag, truth) - 1e-3
            check(f"O3 DP lag {lag} {a} {mode}: score consistent {consistent}, local optimum {local}, >= truth "
                  f"{above} ({sum(p == q for p, q in zip(text, pt))}/97 letters)", consistent and local and above)
            exact += text == pt
        check(f"O3 DP recovers most windows exactly ({exact}/{len(cases)}; quadgrams alone, no order-6 model)",
              exact >= len(cases) // 2)

        # 4. beam ordering and scores (synthetic order-3 model, lag 24)
        P_all, K_all = V.autokey_tables(L.to_int(ct), alpha, mode, lag)
        U, sc = V.lm_beam(P_all, K_all, lag, lm, 300)
        rec = V.lm_total(P_all, K_all, lag, U[:5], lm)
        check("beam scores are sorted and equal the recomputed model score",
              bool(np.all(np.diff(sc) <= 1e-9)) and np.allclose(rec, sc[:5], atol=1e-3))

    # 3. D1 and D2
    pt = PT[100:197]
    ka = L.ALPHS["KA"]
    ct, _ = G.Workflow("d1", [G.Tableau(G.Periodic("PALIMPSEST"), ka, ka, ka, "VIG")]).encrypt(pt)
    r = V.solve_periodic(L.to_int(ct))
    check(f"D1 periodic (KA, VIG, PALIMPSEST): exact ({r['claim']['keyword']}, period {r['period']})",
          r["plaintext"] == pt)
    pt = PT[300:397]
    wf = G.Workflow("d2", [G.IrregularSheetTurns((9, 13), True)])
    ct, _ = wf.encrypt(pt)
    r = V.solve_D2(L.to_int(ct))
    check(f"D2 two turns (9, 13, clockwise): exact ({r['claim']})", r["plaintext"] == pt)
    print("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
