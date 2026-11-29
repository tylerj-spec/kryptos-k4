#!/usr/bin/env python3
"""R122 Phase 1 (PREREGISTRATION section 3): one configuration on R120's 80 registered dev plants (same plants, cipher
parameters and per-plant solver seeds; r120/dev120.py's solve_one), with the table QV or a mixture M(w) =
round((1 - w) * QP + w * QV); solver S120 with K3 x R4 = 10 x 6 and no polish. Synthetic only (no K4 input).
Usage: python3 -I r122/dev122.py --config ID --w W OUT.json"""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "r120")]
import dev120 as D  # noqa: E402

SOURCES = ("ortho122.py", "tables122.py", "dev122.py", "select122.py")


def main():
    import multiprocessing as mp
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--w", type=float, required=True)
    ap.add_argument("out", type=Path)
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit("REFUSED: output exists; no overwrite or retry")
    qp = np.load(ROOT / "r120/data/QP.npy").astype(np.int64)
    qv = np.load(HERE / "data/QV.npy").astype(np.int64)
    D.TABLE = np.round((1 - a.w) * qp + a.w * qv).astype(np.int64)
    D.CFG.update({"config": a.config, "w_QV": a.w, "k3": 10, "r4": 6, "polish": False})
    t0 = time.time()
    ps = D.plants()
    with mp.get_context("fork").Pool(D.WORKERS) as pool:
        rows = list(pool.imap(D.solve_one, list(enumerate(ps))))
    summ = {}
    for k in D.FORMS:
        rk = [r for r in rows if r["form"] == k]
        lost = {}
        for r in rk:
            if r["lost_at"]:
                lost[r["lost_at"]] = lost.get(r["lost_at"], 0) + 1
        summ[k] = {"plants": len(rk), "ge90": sum(r["ge90"] for r in rk), "exact": sum(r["exact"] for r in rk),
                   "witness_failures": sum(not r["witness_ok"] for r in rk), "lost_at": lost}
    rep = {"round": "R122", "config": dict(D.CFG), "summary": summ,
           "dev_score": summ["U"]["exact"] + summ["G"]["ge90"], "rows": rows, "wall_s": round(time.time() - t0, 2),
           "source_sha256": {s: hashlib.sha256((HERE / s).read_bytes()).hexdigest() for s in SOURCES}}
    a.out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"config": rep["config"], "summary": summ, "dev_score": rep["dev_score"]}))


if __name__ == "__main__":
    main()
