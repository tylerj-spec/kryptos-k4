#!/usr/bin/env python3
"""R123 development run (PREREGISTRATION sections 2-3): 40 fresh windows (seed 1230901) from R120's dev texts x forms U
and G, rejected if either form shares a 20-letter substring with any of R120's 80 plant plaintexts; per plant, search A
(S105 as frozen) and search B (S120 with R122's QV, 10 x 6, no polish); each output witnessed and scored under the two
registered judge tables (D4 = probability mixture of QP and QV; QV). Synthetic only (no K4 input).
Usage: python3 -I r123/dev123.py OUT.json"""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import hashlib  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "r122"), str(ROOT / "r120")]
import dev120 as D  # noqa: E402
import dev122_d4 as D4  # noqa: E402

S, S2, C, R114, AK = D.S, D.S2, D.C, D.R114, D.AK
AZ = D.AZ
SEED_PLANTS, SEED_A, SEED_B, WORKERS = 1230901, 1230902, 1230903, 3
NGRAM = 20
SOURCES = ("dev123.py", "select123.py")
QV = None
JUDGES = {}


def r120_grams():
    grams = set()
    for p in D.plants():
        grams.update(p["pt"][i:i + NGRAM] for i in range(len(p["pt"]) - NGRAM + 1))
    return grams


def fresh(forms, grams):
    return not any(v[i:i + NGRAM] in grams for v in forms.values() for i in range(len(v) - NGRAM + 1))


def plants(seed=SEED_PLANTS):
    ts, cf = D.dev_tokens()
    grams = r120_grams()
    rng = random.Random(seed)
    out, rejected = [], 0
    for (b, L, sig) in C.CELLS:
        for src, toks in (("tom_sawyer", ts), ("carter_first_half", cf)):
            while True:
                forms = D.window_forms(rng, toks)
                if fresh(forms, grams):
                    break
                rejected += 1
            s1, s2 = rng.choice([sp for sp in R114.SIGN_PAIRS if -sp[0] * sp[1] == sig])
            A = "".join(rng.sample(AZ, 26))
            c = rng.randrange(26)
            primer = [rng.randrange(26) for _ in range(L)]
            for k in D.FORMS:
                out.append({"source": src, "form": k, "B": b, "L": L, "sigma": sig, "signs": [s1, s2], "A": A, "c": c,
                            "pt": forms[k], "ct": AK.encrypt(forms[k], A, C.B_LIST[b], "A", L, s1, s2, c, primer)})
    return out, rejected


def judge(T, text):
    return int(S2.score_rows(T, np.array([[AZ.index(ch) for ch in text]]))[0]) / S2.SCALE


def record(p, o, tr, B, k3, true_own):
    s1, s2 = p["signs"]
    ok, _ = R114.witness(p["ct"], o["plaintext"], o["A"], B, p["L"], s1, s2, o["c"])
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
        lost = "scorer" if true_own <= o["score"] else "annealer"
    return {"plaintext": o["plaintext"], "letters": n, "witness_ok": ok, "own_score": o["score"],
            "true_own_score": true_own, "lost_at": lost,
            "judge": {j: judge(T, o["plaintext"]) for j, T in JUDGES.items()}}


def solve_one(job):
    i, p = job
    B = C.B_LIST[p["B"]]
    s1, s2 = p["signs"]
    z0 = S.gauge_truth(p["A"], p["c"], s1, s2, p["L"], p["pt"])
    tra = {"z0": z0}
    oa = S.solve(p["ct"], B, p["L"], s1, s2, random.Random(SEED_A * 1000 + i), trace=tra)
    trb = {"z0": z0}
    ob = S2.solve(p["ct"], B, p["L"], s1, s2, random.Random(SEED_B * 1000 + i), QV, k3=10, r4=6, do_polish=False,
                  trace=trb)
    return {"plant": i, "source": p["source"], "form": p["form"], "B": p["B"], "L": p["L"], "sigma": p["sigma"],
            "pt": p["pt"], "truth_judge": {j: judge(T, p["pt"]) for j, T in JUDGES.items()},
            "A": record(p, oa, tra, B, S.K_STAGE3, S.qs([AZ.index(ch) for ch in p["pt"]])),
            "B_": record(p, ob, trb, B, 10, judge(QV, p["pt"]))}


def load():
    global QV
    qp = np.load(ROOT / "r120/data/QP.npy").astype(np.float64)
    qv = np.load(ROOT / "r122/data/QV.npy").astype(np.int64)
    QV = qv
    JUDGES["D4"] = D4.prob_mixture(qp, qv.astype(np.float64))
    JUDGES["QV"] = qv


def main():
    import multiprocessing as mp
    out = Path(sys.argv[1])
    if out.exists():
        raise SystemExit("REFUSED: output exists; no overwrite or retry")
    load()
    t0 = time.time()
    ps, rejected = plants()
    with mp.get_context("fork").Pool(WORKERS) as pool:
        rows = list(pool.imap(solve_one, list(enumerate(ps))))
    rep = {"round": "R123", "seeds": {"plants": SEED_PLANTS, "A": SEED_A, "B": SEED_B}, "windows_rejected": rejected,
           "rows": rows, "wall_s": round(time.time() - t0, 2),
           "judge_sha256": {j: hashlib.sha256(T.astype(np.int64).tobytes()).hexdigest() for j, T in JUDGES.items()},
           "source_sha256": {s: hashlib.sha256((HERE / s).read_bytes()).hexdigest() for s in SOURCES}}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"plants": len(rows), "windows_rejected": rejected, "wall_s": rep["wall_s"]}))


if __name__ == "__main__":
    main()
