#!/usr/bin/env python3
"""R124 Phase 1 (PREREGISTRATION section 4): blind-search calibration on DEVELOPMENT data only. 12 fresh dev plants
(seed 1240904; U for even k, G for odd k; Tom Sawyer when k // 2 is even, else the Carter first half; cell
CELLS[(7k) % 20]; no 20-letter run shared with R120/R123 plants) and 12 nulls (6 uniform random, 6 shuffles of plants
0-5); S123's full 20-cell search; theta = (min R + max N) / 2 if |R| >= 6 and min R > max N, else CALIBRATION_FAIL.
Reads no acceptance book and no K4 file. Usage: python3 -I r124/calib124.py OUT.json"""
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import s123 as X  # noqa: E402

SEED_PLANTS, SEED_A, SEED_B, WORKERS = 1240904, 1240905, 1240908, 3


def items():
    ts, cf = X.D.dev_tokens()
    grams = X.used_grams()
    rng = random.Random(SEED_PLANTS)
    out = []
    for k in range(12):
        kind = "U" if k % 2 == 0 else "G"
        toks = ts if (k // 2) % 2 == 0 else cf
        b, L, sig = X.C.CELLS[(7 * k) % 20]
        forms = X.window(rng, toks, ("U", "G"), reject=lambda f: X.shares(f, grams))
        s1, s2, A, c, primer = X.cipher_params(rng, sig, L)
        pt = forms[kind]
        out.append({"kind": "plant", "form": kind, "source": "tom_sawyer" if toks is ts else "carter_first_half",
                    "B": b, "L": L, "sigma": sig, "pt": pt, "ct": X.encrypt(pt, b, L, s1, s2, A, c, primer)})
    for _ in range(6):
        out.append({"kind": "random", "ct": "".join(rng.choice(X.AZ) for _ in range(97))})
    for k in range(6):
        lst = list(out[k]["ct"])
        rng.shuffle(lst)
        out.append({"kind": "shuffle", "of": k, "ct": "".join(lst)})
    return out


def run(job):
    k, it = job
    o = X.full_search(it["ct"], SEED_A * 1000 + k, SEED_B * 1000 + k, pt=it.get("pt"))
    row = {"item": k, **{key: v for key, v in it.items()}, **o}
    if it["kind"] == "plant":
        row["right_cell"] = o["top_cell"] == [it["B"], it["L"], it["sigma"]]
    return row


def threshold(rows):
    R = [r["T"] for r in rows if r["kind"] == "plant" and r.get("top_letters", 0) >= 90]
    N = [r["T"] for r in rows if r["kind"] != "plant"]
    ok = len(R) >= 6 and min(R) > max(N)
    return {"R": sorted(R), "N": sorted(N), "R_min": min(R) if R else None, "N_max": max(N),
            "theta": round((min(R) + max(N)) / 2, 4) if ok else None,
            "verdict": "CALIBRATED" if ok else "CALIBRATION_FAIL"}


def main():
    import multiprocessing as mp
    out = Path(sys.argv[1])
    if out.exists():
        raise SystemExit("REFUSED: output exists; no overwrite or retry")
    X.load()
    t0 = time.time()
    its = items()
    with mp.get_context("fork").Pool(WORKERS) as pool:
        rows = list(pool.imap(run, list(enumerate(its))))
    th = threshold(rows)
    rep = {"round": "R124", "phase": 1, "seeds": {"plants": SEED_PLANTS, "A": SEED_A, "B": SEED_B}, **th,
           "plants_recovered": len(th["R"]), "right_cell": sum(r.get("right_cell", False) for r in rows),
           "witness_failures": sum(r["witness_failures"] for r in rows), "rows": rows,
           "wall_s": round(time.time() - t0, 2)}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({k: v for k, v in rep.items() if k != "rows"}))


if __name__ == "__main__":
    main()
