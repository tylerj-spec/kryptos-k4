#!/usr/bin/env python3
"""R144 cross-implementation recount on K4: R87's and R88's original exact-check functions (via gate144.original) over
every setting in every mode, compared with the frozen target. Counts only."""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "audit"))
import exact144 as X  # noqa: E402
import gate144 as G  # noqa: E402
from crib_gate import published_positions  # noqa: E402

CT = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_text().strip()
CRIB = published_positions(ROOT)


def job(n):
    out = {m: {"RQ_CA": 0, "RQ_PA": 0, "RX": 0} for m in X.MODES}
    for mode in X.MODES:
        for r in range(n):
            for a in X.A4:
                for d in range(1, 26):
                    out[mode]["RQ_CA"] += G.original(CT, CRIB, mode, ("RQ_CA", a, None, d, n, r))
                    out[mode]["RQ_PA"] += G.original(CT, CRIB, mode, ("RQ_PA", a, None, d, n, r))
                for b in X.A4:
                    for d in (1, -1):
                        out[mode]["RX"] += G.original(CT, CRIB, mode, ("RX", a, b, d, n, r))
    return out


def main():
    with Pool(2) as pool:
        parts = pool.map(job, list(X.NS))
    tot = {m: {k: sum(p[m][k] for p in parts) for k in ("RQ_CA", "RQ_PA", "RX")} for m in X.MODES}
    frozen = json.loads((HERE / "k4/TARGET.json").read_text())["counts"]["K4"]
    res = {"schema": "r144-original-recount-v1", "original_counts": tot,
           "frozen_counts": {m: {k: frozen[m][k] for k in ("RQ_CA", "RQ_PA", "RX")} for m in X.MODES}}
    res["agree"] = res["original_counts"] == res["frozen_counts"]
    (HERE / "eval/ORIGINAL_RECOUNT.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"agree": res["agree"], "original": tot}))


if __name__ == "__main__":
    main()
