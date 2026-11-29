#!/usr/bin/env python3
"""R126 decision (PREREGISTRATION section 5), from the frozen outputs only: CANDIDATE if T(K4) >= theta and T(K4) is
above every null's T; otherwise NO_SIGNAL. Reads no published letter. Usage: python3 -I r126/evaluate126.py OUT.json"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import common126 as K  # noqa: E402


def main():
    out = Path(sys.argv[1])
    K.committed("r126/k4/FROZEN.sha256")
    K.verify_manifest("r126/k4/FROZEN.sha256")
    th = K.theta()
    items = json.loads((HERE / "k4/CANDIDATES.json").read_text())["items"]
    k4, nulls = items[0], items[1:]
    K.need(len(nulls) == 30, "expected 30 nulls")
    tk = k4["T"]
    tn = [r["T"] for r in nulls]
    above = sum(t >= tk for t in tn)
    decision = "CANDIDATE" if tk >= th and all(tk > t for t in tn) else "NO_SIGNAL"
    rep = {"round": "R126", "theta": th, "T_K4": tk, "top_cell_K4": k4["top_cell"], "null_T": sorted(tn),
           "null_T_max": max(tn), "nulls_at_or_above_K4": above, "rank_K4": 1 + above,
           "empirical_p": round((1 + above) / 31, 4), "K4_at_or_above_theta": tk >= th, "decision": decision,
           "NULL_ONLY_TOP": all(tk > t for t in tn),
           "witness_failures": sum(r["witness_failures"] for r in items)}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({k: v for k, v in rep.items() if k != "null_T"}))


if __name__ == "__main__":
    main()
