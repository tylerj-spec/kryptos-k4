#!/usr/bin/env python3
"""R143 cross-implementation recount on K4 (procedure: required for a result that closes a family or yields a
survivor). Builds every setting's 24 pins with numpy, independently of drk.c, and counts feasible settings with
k4kit/pinning/pinning_solver.feasible (pairwise check) in E0 and DROP. Compares with the frozen target. Counts only."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "audit"))
sys.path.insert(0, str(ROOT / "k4kit/pinning"))
import exact143 as X  # noqa: E402
import pinning_solver as PS  # noqa: E402
from crib_gate import published_positions  # noqa: E402


def main():
    ct = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_text().strip()
    crib = published_positions(ROOT)
    cta = np.array([X.AZ.index(ch) for ch in ct])
    p = np.array([X.AZ.index(crib[i]) for i in X.POS])
    tot = {"E0": {"TOTAL": 0, "CA_free": 0, "PA_free": 0}, "DROP": {"TOTAL": 0, "CA_free": 0, "PA_free": 0}}
    for ro in range(X.R):
        c = cta[X.J[ro]]
        kt = X.KT[:, :, :, X.T[ro]]                                        # (25, 2, 4, 24)
        P, C = X.FINV[:, p][None, None], X.FINV[:, c][None, None]          # (1, 1, 4, 24)
        n_ca = np.stack([P + kt, P - kt, kt - P]) % 26                      # (3, 25, 2, 4, 24): op, kp, cv, F
        v_pa = np.stack([C - kt, C + kt, kt - C]) % 26
        for side, node, val in (("CA_free", n_ca.reshape(-1, 24), np.broadcast_to(c, (n_ca.size // 24, 24))),
                                ("PA_free", np.broadcast_to(p, (v_pa.size // 24, 24)), v_pa.reshape(-1, 24))):
            for mode, drop in (("E0", False), ("DROP", True)):
                n = int(PS.feasible(node, val, drop=drop).sum())
                tot[mode][side] += n
                tot[mode]["TOTAL"] += n
    frozen = json.loads((HERE / "k4/TARGET.json").read_text())["counts"]["K4"]
    res = {"schema": "r143-numpy-recount-v1", "numpy_counts": tot,
           "frozen_counts": {m: {k: frozen[m][k] for k in ("TOTAL", "CA_free", "PA_free")} for m in ("E0", "DROP")}}
    res["agree"] = res["numpy_counts"] == res["frozen_counts"]
    (HERE / "eval/NUMPY_RECOUNT.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"agree": res["agree"], "numpy": tot}))


if __name__ == "__main__":
    main()
