#!/usr/bin/env python3
"""R124 arm C (PREREGISTRATION section 4): conditional acceptance. Per book, 20 windows (seed 1240901; window j at cell
CELLS[j]) in forms U, G, H, J sharing the window's cipher parameters (240 plants); S123 at the plant's own cell and sign
pair (seeds A 1240902 * 1000 + i, B 1240903 * 1000 + i). S105's result is S123's component A.
Reads no K4 file. Usage: python3 -I r124/arm_c124.py OUT.json"""
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import s123 as X  # noqa: E402

SEED_PLANTS, SEED_A, SEED_B, WORKERS = 1240901, 1240902, 1240903, 3
KINDS = ("U", "G", "H", "J")


def plants():
    rng = random.Random(SEED_PLANTS)
    out = []
    for bi, (repo, f, h) in enumerate(X.BOOKS):
        toks = X.book_tokens(repo, f, h)
        for j, (b, L, sig) in enumerate(X.C.CELLS):
            forms = X.window(rng, toks, KINDS)
            s1, s2, A, c, primer = X.cipher_params(rng, sig, L)
            for k in KINDS:
                out.append({"book": repo, "window": j, "form": k, "B": b, "L": L, "sigma": sig, "signs": [s1, s2],
                            "A_key": A, "c": c, "pt": forms[k], "ct": X.encrypt(forms[k], b, L, s1, s2, A, c, primer)})
    return out


def lost(tr, r, k3, true_own):
    if r["witness_ok"] and r["letters"] >= 90:
        return None
    if tr["stage1_rank"] is None:
        return "stage1"
    if tr["stage2_rank"] >= X.S.K_STAGE2:
        return "stage2"
    if tr["stage3_rank"] >= k3:
        return "stage3"
    return "scorer" if true_own <= r["own_score"] else "annealer"


def run(job):
    i, p = job
    s1, s2 = p["signs"]
    z0 = X.S.gauge_truth(p["A_key"], p["c"], s1, s2, p["L"], p["pt"])
    ta, tb = {"z0": z0}, {"z0": z0}
    o = X.solve_at(p["ct"], p["B"], p["L"], s1, s2, random.Random(SEED_A * 1000 + i), random.Random(SEED_B * 1000 + i),
                   pt=p["pt"], trace_a=ta, trace_b=tb)
    o["srchA"]["lost_at"] = lost(ta, o["srchA"], X.S.K_STAGE3, X.S.qs([X.AZ.index(ch) for ch in p["pt"]]))
    idx = X.np.array([[X.AZ.index(ch) for ch in p["pt"]]])
    o["srchB"]["lost_at"] = lost(tb, o["srchB"], 10, int(X.S2.score_rows(X.QV, idx)[0]) / X.S2.SCALE)
    picked = o["srch" + o["pick"]] if o["pick"] else None
    return {"plant": i, **{k: v for k, v in p.items() if k != "A_key"}, **o,
            "letters": picked["letters"] if picked else 0, "truth_d4": X.judge(p["pt"])}


def main():
    import multiprocessing as mp
    out = Path(sys.argv[1])
    if out.exists():
        raise SystemExit("REFUSED: output exists; no overwrite or retry")
    if not (HERE / "calib/CALIBRATION.json").exists():
        raise SystemExit("REFUSED: Phase 1 calibration must be frozen first")
    X.load()
    t0 = time.time()
    ps = plants()
    with mp.get_context("fork").Pool(WORKERS) as pool:
        rows = list(pool.imap(run, list(enumerate(ps))))
    rep = {"round": "R124", "arm": "C", "seeds": {"plants": SEED_PLANTS, "A": SEED_A, "B": SEED_B}, "rows": rows,
           "wall_s": round(time.time() - t0, 2)}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"plants": len(rows), "wall_s": rep["wall_s"]}))


if __name__ == "__main__":
    main()
