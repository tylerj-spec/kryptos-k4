#!/usr/bin/env python3
"""R129 evaluation (PREREGISTRATION section 5). Runs only after all 6 null chunks and nulls/FROZEN.sha256 are committed.
Primary: p0 = (1 + #{new nulls with top-cell agreement >= a0}) / 301 for R127's frozen a0 = 5, on the 300 new nulls
alone; ABOVE_CHANCE if p0 <= 0.01, CHANCE if p0 >= 0.05, else INCONCLUSIVE. Secondary: pooled with R127's 30 nulls,
best-over-cells agreement, and T(K4)'s rank among 330 nulls. The published letters are read only here.
Usage: python3 -I r129/evaluate129.py OUT.json"""
import ast
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE)]
import common129 as K  # noqa: E402


def clues():
    path = ROOT / "r73/sealed/reveal_k4.py"
    K.need(K.sha_file(path) == K.CLUE_SHA, "published observation source changed")
    found = [ast.literal_eval(n.value) for n in ast.parse(path.read_text()).body
             if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CLUES" for t in n.targets)]
    K.need(len(found) == 1, "expected one CLUES literal")
    obs = {s + i: ch for s, text in found[0] for i, ch in enumerate(text)}
    K.need(len(obs) == 24, "expected 24 published letters")
    return obs


def agreement(pt, obs):
    return 0 if pt is None else sum(pt[p] == ch for p, ch in obs.items())


def main():
    out = Path(sys.argv[1])
    K.committed("r129/nulls/FROZEN.sha256")
    frozen = K.verify_manifest("r129/nulls/FROZEN.sha256")
    K.need(all(f"r129/nulls/CHUNK_{c}.json" in frozen for c in range(K.N_CHUNKS)), "not every chunk is frozen")
    items = []
    for c in range(K.N_CHUNKS):
        items += json.loads((HERE / f"nulls/CHUNK_{c}.json").read_text())["items"]
    K.need(sorted(r["k"] for r in items) == list(range(1, 301)), "expected nulls k = 1..300")
    r127_cc = json.loads((ROOT / "r127/k4/CLUE_CHECK.json").read_text())
    r127_ev = json.loads((ROOT / "r127/k4/EVALUATION.json").read_text())
    a0, s0, tk = r127_cc["primary"]["a0"], r127_cc["secondary"]["K4_max_any_cell"], r127_ev["T_K4"]
    obs = clues()
    prim, sec = [], []
    for r in items:
        top = next(c for c in r["cells"] if [c["B"], c["L"], c["sigma"]] == r["top_cell"])
        prim.append(agreement(top["plaintext"], obs))
        sec.append(max(agreement(c["plaintext"], obs) for c in r["cells"]))
    n_ge = sum(a >= a0 for a in prim)
    p0 = (1 + n_ge) / 301
    reading = "ABOVE_CHANCE" if p0 <= 0.01 else ("CHANCE" if p0 >= 0.05 else "INCONCLUSIVE")
    old_prim = r127_cc["primary"]["null_top_cell_agreements"]
    old_sec = r127_cc["secondary"]["null_max_any_cell"]
    old_t = r127_ev["null_T"]
    pooled_ge = n_ge + sum(a >= a0 for a in old_prim)
    sec_ge = sum(a >= s0 for a in sec)
    t_all = [r["T"] for r in items] + old_t
    dist = {str(v): prim.count(v) for v in sorted(set(prim))}
    rep = {"round": "R129", "a0": a0, "primary": {"new_null_top_cell_agreements_distribution": dist,
                                                   "new_nulls_at_or_above_a0": n_ge, "p0": round(p0, 4),
                                                   "reading": reading},
           "secondary": {"pooled_331_p0": round((1 + pooled_ge) / 331, 4), "pooled_at_or_above_a0": pooled_ge,
                         "K4_max_any_cell": s0, "new_nulls_max_any_cell_at_or_above": sec_ge,
                         "max_any_cell_p": round((1 + sec_ge) / 301, 4),
                         "T_K4": tk, "nulls_T_at_or_above_K4_of_330": sum(t >= tk for t in t_all),
                         "T_rank_of_331": 1 + sum(t >= tk for t in t_all)},
           "new_null_mean_top_cell_agreement": round(sum(prim) / len(prim), 3),
           "witness_failures": sum(r["witness_failures"] for r in items)}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps(rep))


if __name__ == "__main__":
    main()
