#!/usr/bin/env python3
"""R126 post-freeze clue check (PREREGISTRATION section 6). Runs only after k4/FROZEN.sha256 and k4/EVALUATION.json are
committed. Primary: agreement a0 of K4's top-cell picked plaintext with the 24 published letters, against the same
count for each of the 30 nulls (matched chance baseline): rank and empirical p0 = (1 + #{nulls >= a0}) / 31.
Secondary (diagnostic): the best agreement over the 20 cells, with its own null baseline. Changes nothing upstream.
Usage: python3 -I r126/cluecheck126.py OUT.json"""
import ast
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE)]
import common126 as K  # noqa: E402


def clues():
    path = ROOT / "r73/sealed/reveal_k4.py"
    K.need(K.sha_file(path) == K.CLUE_SHA, "published observation source changed")
    found = [ast.literal_eval(n.value) for n in ast.parse(path.read_text()).body
             if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CLUES" for t in n.targets)]
    K.need(len(found) == 1, "expected one CLUES literal")
    obs = {s + i: ch for s, text in found[0] for i, ch in enumerate(text)}
    K.need(len(obs) == 24, "expected 24 published letters")
    return obs


def picked(cell):
    return None if cell["pick"] is None else cell["srch" + cell["pick"]]["plaintext"]


def agreement(pt, obs):
    return 0 if pt is None else sum(pt[p] == ch for p, ch in obs.items())


def main():
    out = Path(sys.argv[1])
    for rel in ("r126/k4/FROZEN.sha256", "r126/k4/EVALUATION.json"):
        K.committed(rel)
    K.verify_manifest("r126/k4/FROZEN.sha256")
    obs = clues()
    ev = json.loads((HERE / "k4/EVALUATION.json").read_text())
    items = json.loads((HERE / "k4/CANDIDATES.json").read_text())["items"]
    prim, sec = [], []
    for r in items:
        top = next(c for c in r["cells"] if [c["B"], c["L"], c["sigma"]] == r["top_cell"])
        prim.append(agreement(picked(top), obs))
        sec.append(max(agreement(picked(c), obs) for c in r["cells"]))
    a0, s0 = prim[0], sec[0]
    n_ge = sum(a >= a0 for a in prim[1:])
    s_ge = sum(a >= s0 for a in sec[1:])
    label = None
    if ev["decision"] == "CANDIDATE":
        label = "VERIFIED_CANDIDATE" if a0 >= 18 and all(a0 > a for a in prim[1:]) else "FALSE_CANDIDATE"
    k4_cells = [{"cell": [c["B"], c["L"], c["sigma"]], "score": c["score"], "pick": c["pick"],
                 "agreement": agreement(picked(c), obs)} for c in items[0]["cells"]]
    res = {"round": "R126", "decision": ev["decision"], "label": label,
           "primary": {"K4_top_cell": items[0]["top_cell"], "a0": a0, "null_top_cell_agreements": prim[1:],
                       "nulls_at_or_above": n_ge, "rank": 1 + n_ge, "empirical_p0": round((1 + n_ge) / 31, 4),
                       "exceeds_every_null": n_ge == 0},
           "secondary": {"K4_max_any_cell": s0, "null_max_any_cell": sec[1:], "nulls_at_or_above": s_ge,
                         "empirical_p": round((1 + s_ge) / 31, 4)},
           "expected_by_chance_per_cell": round(24 / 26, 3), "K4_cells": k4_cells}
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"decision": ev["decision"], "label": label, "a0": a0, "p0": res["primary"]["empirical_p0"],
                      "null_top": sorted(prim[1:]), "secondary_max": s0,
                      "secondary_p": res["secondary"]["empirical_p"]}))


if __name__ == "__main__":
    main()
