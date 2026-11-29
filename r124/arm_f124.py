#!/usr/bin/env python3
"""R124 arm F (PREREGISTRATION section 4): blind acceptance. 12 plants (seed 1240906; plant k from book k // 4, U for
even k and G for odd k, cell CELLS[(7k) % 20], own cipher parameters) and 12 nulls (6 uniform random, 6 shuffles of the
even-index plants); S123's full 20-cell search (seeds A 1240907 * 1000 + k, B 1240909 * 1000 + k); accepted if
T >= theta from the frozen Phase 1 calibration. Reads no K4 file. Usage: python3 -I r124/arm_f124.py OUT.json"""
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import s123 as X  # noqa: E402

SEED_PLANTS, SEED_A, SEED_B, WORKERS = 1240906, 1240907, 1240909, 3


def items():
    rng = random.Random(SEED_PLANTS)
    toks = [X.book_tokens(*bk) for bk in X.BOOKS]
    out = []
    for k in range(12):
        kind = "U" if k % 2 == 0 else "G"
        b, L, sig = X.C.CELLS[(7 * k) % 20]
        forms = X.window(rng, toks[k // 4], ("U", "G"))
        s1, s2, A, c, primer = X.cipher_params(rng, sig, L)
        pt = forms[kind]
        out.append({"kind": "plant", "form": kind, "book": X.BOOKS[k // 4][0], "B": b, "L": L, "sigma": sig, "pt": pt,
                    "ct": X.encrypt(pt, b, L, s1, s2, A, c, primer)})
    for _ in range(6):
        out.append({"kind": "random", "ct": "".join(rng.choice(X.AZ) for _ in range(97))})
    for k in range(0, 12, 2):
        lst = list(out[k]["ct"])
        rng.shuffle(lst)
        out.append({"kind": "shuffle", "of": k, "ct": "".join(lst)})
    return out


def run(job):
    k, it = job
    o = X.full_search(it["ct"], SEED_A * 1000 + k, SEED_B * 1000 + k, pt=it.get("pt"))
    row = {"item": k, **it, **o}
    if it["kind"] == "plant":
        row["right_cell"] = o["top_cell"] == [it["B"], it["L"], it["sigma"]]
    return row


def main():
    import multiprocessing as mp
    out = Path(sys.argv[1])
    if out.exists():
        raise SystemExit("REFUSED: output exists; no overwrite or retry")
    cal = json.loads((HERE / "calib/CALIBRATION.json").read_text())
    X.load()
    t0 = time.time()
    if cal["verdict"] != "CALIBRATED":
        raise SystemExit("REFUSED: CALIBRATION_FAIL; arm F does not run")
    its = items()
    with mp.get_context("fork").Pool(WORKERS) as pool:
        rows = list(pool.imap(run, list(enumerate(its))))
    for r in rows:
        r["accepted"] = r["T"] is not None and r["T"] >= cal["theta"]
    rep = {"round": "R124", "arm": "F", "theta": cal["theta"],
           "seeds": {"plants": SEED_PLANTS, "A": SEED_A, "B": SEED_B}, "rows": rows,
           "wall_s": round(time.time() - t0, 2)}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"items": len(rows), "accepted": [r["item"] for r in rows if r["accepted"]],
                      "wall_s": rep["wall_s"]}))


if __name__ == "__main__":
    main()
