#!/usr/bin/env python3
"""R142 cross-implementation recount (k4kit/pinning procedure: required for a result that closes a family).
Runs the gate's independent per-setting checker (gate142.brute_one, pins on the free wiring itself) over all
199,680 settings on K4 in every mode and compares the counts with the frozen target. Counts only."""
import hashlib
import json
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "audit"))
import exact142 as X  # noqa: E402
import gate142 as G  # noqa: E402
from crib_gate import published_positions  # noqa: E402

CT = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_text().strip()
CRIB = published_positions(ROOT)


def job(mode):
    out = {}
    for k, rot in X.VARIANTS:
        v = f"{k}/{rot}"
        out[v] = sum(G.brute_one(CT, CRIB, mode, li, v) for li in range(len(X.LAB)))
    out["TOTAL"] = sum(out.values())
    return mode, out


def main():
    assert hashlib.sha256((ROOT / "r39/ic_gate/k4_ciphertext.txt").read_bytes()).hexdigest() == \
        "2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3"
    with Pool(2) as pool:
        brute = dict(pool.map(job, X.MODES))
    frozen = json.loads((HERE / "k4/TARGET.json").read_text())["counts"]["K4"]
    res = {"schema": "r142-brute-recount-v1", "brute_counts": brute, "frozen_counts": frozen,
           "agree": all(brute[m][v] == frozen[m][v] for m in X.MODES for v in brute[m])}
    (HERE / "eval/BRUTE_RECOUNT.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"agree": res["agree"], "totals": {m: brute[m]["TOTAL"] for m in brute}}))


if __name__ == "__main__":
    main()
