#!/usr/bin/env python3
"""R128 decision (PREREGISTRATION section 4), from the frozen aggregates only. Part A per route: EXCLUDED_EXACT if every
cell with equations is INCONSISTENT, else PARTIAL; LEAD_A if its primary-only INCONSISTENT count is below every R109
shuffle's. Part B per route: EXCLUDED_EXACT if no cell is OPEN, NO_POWER if fewer than 2 published pairs under both pair
alignments, else PARTIAL; LEAD_B if K4's OPEN count exceeds the maximum over all 260 route-shuffle pairs.
Usage: python3 -I r128/evaluate128.py OUT.json"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def need(cond, msg):
    if not cond:
        raise SystemExit("REFUSED: " + msg)


def main():
    out = Path(sys.argv[1])
    got = subprocess.run(["git", "show", "HEAD:r128/k4/FROZEN.sha256"], cwd=ROOT, capture_output=True)
    need(got.returncode == 0 and got.stdout == (HERE / "k4/FROZEN.sha256").read_bytes(), "freeze not committed")
    agg = json.loads((HERE / "k4/AGGREGATES.json").read_text())
    r109 = json.loads((ROOT / "r109/k4/VERDICTS.json").read_text())
    shuf = [x["primary_counts"].get("INCONSISTENT", 0) for x in r109["primary_only_counts"] if x["id"] != "K4"]
    need(len(shuf) == 20, "expected R109's 20 shuffles")
    null_b = [n for r in agg["routes"] for n in r["part_b"]["null_open"]]
    need(len(null_b) == 260, "expected 260 route-shuffle pairs")
    null_max = max(null_b)
    rows = []
    for r in agg["routes"]:
        a, b = r["part_a"], r["part_b"]
        with_eq = sum(v for k, v in a["exact_counts"].items() if k != "NO_EQUATIONS")
        inc = a["exact_counts"].get("INCONSISTENT", 0)
        drop = sum(c.get("drop", False) for c in a["inconsistent_cells"].values())
        prim_inc = a["primary_counts"].get("INCONSISTENT", 0)
        va = "EXCLUDED_EXACT" if with_eq and inc == with_eq else "PARTIAL"
        npairs = max(b["pairs"].values())
        vb = "EXCLUDED_EXACT" if b["totals"]["OPEN"] == 0 else ("NO_POWER" if npairs < 2 else "PARTIAL")
        rows.append({"route": r["route"],
                     "A": {"verdict": va, "cells_with_equations": with_eq, "inconsistent": inc, "excluded_drop": drop,
                           "undecided": a["exact_counts"].get("UNDECIDED", 0), "primary_inconsistent": prim_inc,
                           "LEAD_A": prim_inc < min(shuf), "excluded_cells": sorted(a["inconsistent_cells"])},
                     "B": {"verdict": vb, "pairs": b["pairs"], "totals": b["totals"],
                           "null_open_this_route": b["null_open"], "LEAD_B": b["totals"]["OPEN"] > null_max}})
    rep = {"round": "R128", "R109_shuffle_primary_inconsistent": shuf, "partB_null_open_max": null_max,
           "routes": rows,
           "summary": {"A_excluded_exact_routes": [x["route"] for x in rows if x["A"]["verdict"] == "EXCLUDED_EXACT"],
                       "A_inconsistent_total": sum(x["A"]["inconsistent"] for x in rows),
                       "A_drop_total": sum(x["A"]["excluded_drop"] for x in rows),
                       "B_excluded_exact_routes": [x["route"] for x in rows if x["B"]["verdict"] == "EXCLUDED_EXACT"],
                       "B_no_power_routes": [x["route"] for x in rows if x["B"]["verdict"] == "NO_POWER"],
                       "B_excl_total": sum(x["B"]["totals"]["EXCL"] + x["B"]["totals"]["EXCL_DROP"] for x in rows),
                       "LEAD_A": [x["route"] for x in rows if x["A"]["LEAD_A"]],
                       "LEAD_B": [x["route"] for x in rows if x["B"]["LEAD_B"]]}}
    rep["stop"] = bool(rep["summary"]["LEAD_A"] or rep["summary"]["LEAD_B"])
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps(rep["summary"]))


if __name__ == "__main__":
    main()
