#!/usr/bin/env python3
"""R130 evaluation (PREREGISTRATION section 5). Reads only the frozen target output and the frozen gate; writes a
deterministic EVALUATION.json. Usage: python3 -I r130/evaluate130.py r130/eval/EVALUATION.json"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AGG = "r130/k4/AGGREGATES.json"
FREEZE = "r130/k4/FROZEN.sha256"
GATE = "r130/holdout/GATE.json"


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def need(cond, msg):
    if not cond:
        raise SystemExit("REFUSED: " + msg)


def upper95_zero(n):
    """Exact one-sided 97.5% (two-sided 95%) upper bound for 0 events in n trials."""
    return round(1 - 0.025 ** (1 / n), 6)


def main():
    out = Path(sys.argv[1])
    listed = {}
    for line in (ROOT / FREEZE).read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        need(sha_file(ROOT / name) == digest, f"freeze mismatch for {name}")
        listed[name] = digest
    need(AGG in listed, "aggregates not frozen")
    agg = json.loads((ROOT / AGG).read_text())
    gate = json.loads((ROOT / GATE).read_text())
    need(gate["gate_verdict"] == "GO", "gate was not GO")

    cells = []
    for c in agg["k4_cells"]:
        if c["exact_survivors"]:
            v = "SURVIVORS"
        elif c["drop_survivors"]:
            v = "EXCLUDED_EXACT"
        else:
            v = "EXCLUDED"
        cells.append({"arm": c["arm"], "s": c["s"], "verdict": v, "exact_survivors": c["exact_survivors"],
                      "drop_survivors": c["drop_survivors"], "implementations_agree": c["implementations_agree"]})
    arm_a = cells[0]
    arm_b = cells[1:]
    need(arm_a["s"] == 0 and [c["s"] for c in arm_b] == list(range(1, 25)), "unexpected cells")
    b_counts = {v: sum(c["verdict"] == v for c in arm_b) for v in ("EXCLUDED", "EXCLUDED_EXACT", "SURVIVORS")}

    null = agg["null"]
    n = null["n"]
    xc = null["reference_crosscheck"]
    disagreements = [c["s"] for c in cells if not c["implementations_agree"]]
    stop1 = bool(disagreements) or xc["all_cells_agree"] != xc["shuffles"]
    survivors = [c for c in cells if c["exact_survivors"] or c["drop_survivors"]]
    stop3 = bool(survivors)

    def rate(k):
        r = {"count": k, "n": n, "rate": round(k / n, 6)}
        if k == 0:
            r["upper95"] = upper95_zero(n)
        return r

    t = null["tally"]
    res = {"round": "R130",
           "arm_A": {"verdict": arm_a["verdict"], "exact_survivors": arm_a["exact_survivors"],
                     "drop_survivors": arm_a["drop_survivors"], "gate_power": gate["G7_null_rates"]["arm_A"]["power"]},
           "arm_B": {"cells_by_verdict": b_counts, "gate_power": gate["G7_null_rates"]["arm_B"]["power"]},
           "cells": cells,
           "matched_null": {"A_with_exact": rate(t["A"]["with_exact"]), "A_with_drop": rate(t["A"]["with_drop"]),
                            "B_with_exact_any_shift": rate(t["B"]["with_exact_any_shift"]),
                            "B_with_drop_any_shift": rate(t["B"]["with_drop_any_shift"]),
                            "reference_crosscheck": xc},
           "stop_condition_1_disagreement": stop1, "disagreeing_cells": disagreements,
           "stop_condition_3_possible_plaintext": stop3,
           "survivor_cells": [{"arm": c["arm"], "s": c["s"], "exact": c["exact_survivors"],
                               "drop": c["drop_survivors"]} for c in survivors]}
    if stop1:
        res["verdict"] = "NO_VERDICT: implementations disagree (stop condition 1)"
    elif stop3:
        res["verdict"] = ("SURVIVORS: possible K4 plaintext under the M-94 hypothesis (stop condition 3); "
                          "report for independent review, submit nothing")
    else:
        res["verdict"] = ("EXCLUDED: no M-94 setting (documented disks, any order, any row per line, start shift "
                          "0-24) fits the 24 published letters, exactly or with one letter dropped")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(res["verdict"])


if __name__ == "__main__":
    main()
