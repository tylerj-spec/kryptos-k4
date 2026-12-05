#!/usr/bin/env python3
"""R131 evaluation (PREREGISTRATION section 7). Reads only the frozen target output, the frozen gate and the registered
power table; writes a deterministic EVALUATION.json. Usage: python3 -I r131/evaluate131.py r131/eval/EVALUATION.json"""
import hashlib
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AGG = "r131/k4/AGGREGATES.json"
FREEZE = "r131/k4/FROZEN.sha256"
GATE = "r131/holdout/GATE.json"
TABLE = "r131/data/POWER_TABLE.json"


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def need(cond, msg):
    if not cond:
        raise SystemExit("REFUSED: " + msg)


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
    table = json.loads((ROOT / TABLE).read_text())

    cells, survivors = [], []
    for o in ("TS", "ST"):
        decided = set(table["power_periods"][o])
        for p in range(1, 27):
            k4_distinct, k4_settings = agg["k4_totals"][o][str(p)]
            nulls = [n[o][str(p)][1] for n in agg["null"]["totals"]]
            cell = {"order": o, "p": p, "E_settings": table["E_settings"][o][str(p)],
                    "k4_passing_settings": k4_settings, "k4_passing_placements": k4_distinct,
                    "null_median": statistics.median(nulls), "null_max": max(nulls)}
            if p in decided:
                cell["verdict"] = "EXCLUDED" if k4_settings == 0 else "SURVIVORS"
                if k4_settings:
                    survivors.append({"order": o, "p": p, "settings": k4_settings})
            else:
                cell["verdict"] = "UNDECIDED"
            cells.append(cell)
    rc = agg["reference_recheck"]
    stop1 = rc["n_disagreements"] > 0
    stop3 = bool(survivors)
    res = {"round": "R131", "cells": cells,
           "decided": {o: table["power_periods"][o] for o in ("TS", "ST")},
           "excluded_cells": sum(c["verdict"] == "EXCLUDED" for c in cells),
           "survivor_cells": survivors, "undecided_cells": sum(c["verdict"] == "UNDECIDED" for c in cells),
           "reference_recheck": {"settings": rc["settings"], "disagreements": rc["n_disagreements"]},
           "stop_condition_1_disagreement": stop1, "stop_condition_3_possible_plaintext": stop3}
    if stop1:
        res["verdict"] = "NO_VERDICT: implementations disagree on K4 (stop condition 1)"
    elif stop3:
        res["verdict"] = ("SURVIVORS in decided cells: possible K4 plaintext under the AMSCO + periodic hypothesis "
                          "(stop condition 3); report for independent review, submit nothing")
    else:
        res["verdict"] = ("EXCLUDED in all decided cells: no AMSCO setting (widths 2-9) with a periodic substitution "
                          "in the 8 fixed-alphabet variants fits the 24 published letters (TS periods 1-18, ST periods "
                          "1-23); other periods undecided")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(res["verdict"])


if __name__ == "__main__":
    main()
