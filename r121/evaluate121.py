#!/usr/bin/env python3
"""R121 decision (PREREGISTRATION section 4; UNDECIDED per Amendment 1), from the frozen aggregates only. Usage: python3 -I r121/evaluate121.py OUT.json"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def main():
    out = Path(sys.argv[1])
    frozen = {}
    for line in (HERE / "k4/FROZEN.sha256").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        frozen[name] = digest
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"REFUSED: frozen file changed: {name}")
    rows = json.loads((HERE / "k4/AGGREGATES.json").read_text())["vectors"]
    stop = [r["vector"] for r in rows if r["x115"] != "OPEN" and r["c121"] == "FEASIBLE"]
    per = {}
    for order in ("1", "2"):
        rk = [r for r in rows if len(r["vector"].split(",")) == int(order)]
        drop = sum(r["c121_drop"] in ("EXCL_DROP", "IMPLIED_BY_X115") for r in rk)
        feas = sorted(r["vector"] for r in rk if r["c121"] == "FEASIBLE")
        undec = sorted(r["vector"] for r in rk if r["c121"] == "UNDECIDED")
        fam = ("EXCLUDED_DROP" if drop == len(rk) else
               "EXCLUDED_EXACT" if not feas and not undec else "PARTIAL")
        per[order] = {"vectors": len(rk), "c121_feasible": len(feas), "c121_undecided": len(undec),
                      "undecided_vectors": undec, "c121_excl_exact": len(rk) - len(feas) - len(undec),
                      "excl_drop_level": drop, "family_verdict": fam, "feasible_vectors": feas,
                      "x115_open_now_excl": sum(r["x115"] == "OPEN" and r["c121"] == "EXCL" for r in rk),
                      "x115_exact_only_now_drop": sum(r["x115"] == "EXCL" and r["c121_drop"] == "EXCL_DROP"
                                                      for r in rk)}
    primary = {r["vector"]: {"c121": r["c121"], "feasible_states": r["feasible_states"],
                             "undecided_states": r["undecided_states"], "c121_drop": r["c121_drop"]}
               for r in rows if "feasible_states" in r}
    res = {"stop_condition_x115_excluded_but_feasible": stop, "per_order": per, "primary_8": primary,
           "aggregates_sha256": frozen["r121/k4/AGGREGATES.json"]}
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"stop": stop, "per_order": {k: {x: v[x] for x in v if x != "feasible_vectors"}
                                                  for k, v in per.items()}, "primary_8": primary}))


if __name__ == "__main__":
    main()
