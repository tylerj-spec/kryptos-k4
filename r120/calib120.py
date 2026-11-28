#!/usr/bin/env python3
"""R120 Phase 1b (PREREGISTRATION section 3): the full 20-cell search with the selected S120 configuration on 12 dev
plants (form U, cells cycling) and 12 dev nulls (6 uniform random strings, 6 letter-shuffles of the first 6 plants);
sets the acceptance threshold on the top score. Synthetic only. Usage: python3 -I r120/calib120.py OUT.json"""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import json  # noqa: E402
import random  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE)]
import dev120 as D  # noqa: E402
import solve120 as S2  # noqa: E402

SEED_PLANTS, SEED_SOLVER, WORKERS = 1200903, 1200904, 3
TABLE, CFG = None, None


def search(ct, seed):
    """S120 on every R111 cell (representative sign pair per sigma); returns (T, per-cell rows)."""
    rng = random.Random(seed)
    rows = []
    for b, L, sig in D.C.CELLS:
        s1, s2 = D.C.SIGMA_CELLS[sig]
        B = D.C.B_LIST[b]
        o = S2.solve(ct, B, L, s1, s2, rng, TABLE, k3=CFG["k3"], r4=CFG["r4"], do_polish=CFG["polish"])
        ok, _ = D.R114.witness(ct, o["plaintext"], o["A"], B, L, s1, s2, o["c"])
        rows.append({"B": b, "L": L, "sigma": sig, "score": o["score"], "witness_ok": ok,
                     "plaintext": o["plaintext"]})
    valid = [r for r in rows if r["witness_ok"]]
    return (max(r["score"] for r in valid) if valid else None), rows


def run(job):
    k, item = job
    T, rows = search(item["ct"], SEED_SOLVER * 1000 + k)
    top = max((r for r in rows if r["witness_ok"]), key=lambda r: r["score"])
    out = {"kind": item["kind"], "T": T, "top_cell": [top["B"], top["L"], top["sigma"]],
           "witness_failures": sum(not r["witness_ok"] for r in rows)}
    if item["kind"] == "plant":
        out["right_cell"] = out["top_cell"] == [item["B"], item["L"], item["sigma"]]
        out["letters"] = sum(a == b for a, b in zip(top["plaintext"], item["pt"]))
    return out


def main():
    import multiprocessing as mp
    global TABLE, CFG
    out = Path(sys.argv[1])
    if out.exists():
        raise SystemExit("REFUSED: output exists; no overwrite or retry")
    sel = json.loads((HERE / "dev/SELECTION.json").read_text())
    if sel["verdict"] != "DEV_PASS":
        raise SystemExit("REFUSED: no DEV_PASS; Phase 1b does not run")
    CFG = sel["configs"][sel["selected"]]["config"]
    qp, qf = S2.load_tables()
    TABLE = qp if CFG["w"] is None else S2.combined_table(qp, qf, CFG["w"])
    ts, cf = D.dev_tokens()
    rng = random.Random(SEED_PLANTS)
    items = []
    for k in range(12):
        b, L, sig = D.C.CELLS[(7 * k) % 20]
        toks = ts if k % 2 == 0 else cf
        pt = D.window_forms(rng, toks)["U"]
        s1, s2 = rng.choice([sp for sp in D.R114.SIGN_PAIRS if -sp[0] * sp[1] == sig])
        A = "".join(rng.sample(D.AZ, 26))
        c = rng.randrange(26)
        ct = D.AK.encrypt(pt, A, D.C.B_LIST[b], "A", L, s1, s2, c, [rng.randrange(26) for _ in range(L)])
        items.append({"kind": "plant", "B": b, "L": L, "sigma": sig, "pt": pt, "ct": ct})
    for _ in range(6):
        items.append({"kind": "random", "ct": "".join(rng.choice(D.AZ) for _ in range(97))})
    for k in range(6):
        lst = list(items[k]["ct"])
        rng.shuffle(lst)
        items.append({"kind": "shuffle", "ct": "".join(lst)})
    t0 = time.time()
    with mp.get_context("fork").Pool(WORKERS) as pool:
        rows = list(pool.imap(run, list(enumerate(items))))
    plants = [r["T"] for r in rows if r["kind"] == "plant"]
    nulls = [r["T"] for r in rows if r["kind"] != "plant"]
    pmin, nmax = min(plants), max(nulls)
    thr = round((pmin + nmax) / 2, 4) if pmin > nmax else round(nmax + 1, 4)
    rep = {"round": "R120", "phase": "1b", "config": CFG, "seeds": {"plants": SEED_PLANTS, "solver": SEED_SOLVER},
           "plant_T_min": pmin, "null_T_max": nmax, "separated": pmin > nmax, "threshold": thr,
           "right_cell": sum(r.get("right_cell", False) for r in rows), "rows": rows,
           "wall_s": round(time.time() - t0, 2)}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({k: v for k, v in rep.items() if k != "rows"}))


if __name__ == "__main__":
    main()
