#!/usr/bin/env python3
"""R122 Phase 1, the one disclosed further configuration D4 (r122/dev/D4_SPEC.md): a probability-space mixture
T(q) = round(10^4 * log10(0.5 * 10^(QP[q]/10^4) + 0.5 * 10^(QV[q]/10^4))), on the same 80 dev plants, seeds and
solver as D1-D3 (r120/dev120.py's solve_one; K3 x R4 = 10 x 6; no polish). Synthetic only (no K4 input).
Usage: python3 -I r122/dev122_d4.py OUT.json"""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "r120")]
import dev120 as D  # noqa: E402

SOURCES = ("ortho122.py", "tables122.py", "dev122.py", "select122.py", "dev122_d4.py")
LN10 = math.log(10.0)


def prob_mixture(qp, qv, a=0.5):
    """round(10^4 * log10(a * 10^(qp/10^4) + (1 - a) * 10^(qv/10^4))), computed with logaddexp."""
    x = qp / 1e4 * LN10 + math.log(a)
    y = qv / 1e4 * LN10 + math.log(1 - a)
    return np.round(np.logaddexp(x, y) / LN10 * 1e4).astype(np.int64)


def main():
    import multiprocessing as mp
    out = Path(sys.argv[1])
    if out.exists():
        raise SystemExit("REFUSED: output exists; no overwrite or retry")
    qp = np.load(ROOT / "r120/data/QP.npy").astype(np.float64)
    qv = np.load(HERE / "data/QV.npy").astype(np.float64)
    D.TABLE = prob_mixture(qp, qv)
    D.CFG.update({"config": "D4", "mixture": "probability", "a_QP": 0.5, "k3": 10, "r4": 6, "polish": False})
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
           "table_sha256": hashlib.sha256(D.TABLE.astype(np.int64).tobytes()).hexdigest(),
           "source_sha256": {s: hashlib.sha256((HERE / s).read_bytes()).hexdigest() for s in SOURCES}}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"config": rep["config"], "summary": summ, "dev_score": rep["dev_score"]}))


if __name__ == "__main__":
    main()
