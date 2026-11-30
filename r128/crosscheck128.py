#!/usr/bin/env python3
"""R128 post-freeze cross-check (PREREGISTRATION section 4): R109's DFS re-decides every Part A INCONSISTENT cell on
unroute(K4); R112's reference re-decides 50 random Part B (route, convention, period) cells (seed 1280902). Any
disagreement is a stop condition. Usage: python3 -I r128/crosscheck128.py OUT.json"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE)]
import run_target128 as T  # noqa: E402

SEED = 1280902


def main():
    out = Path(sys.argv[1])
    T.verify_manifest("r128/k4/FROZEN.sha256")
    T.committed("r128/k4/FROZEN.sha256")
    agg = json.loads((HERE / "k4/AGGREGATES.json").read_text())
    ct = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_bytes().decode("ascii").strip()
    T.need(T.sha_file(ROOT / "r39/ic_gate/k4_ciphertext.txt") == T.CT_SHA, "ciphertext hash mismatch")
    obs = T.observations()
    hyp = [obs.get(i) for i in range(97)]
    perms = {r["name"]: r["perm"] for r in T.RT.routes()}
    a_dis = a_n = 0
    for r in agg["routes"]:
        xs = T.RT.unroute(ct, perms[r["route"]])
        for name in r["part_a"]["inconsistent_cells"]:
            L = int(name.split("_")[0][1:])
            s = name.split("_")[1][1:]
            s1, s2 = int(s[:2]), int(s[2:])
            F = name.split("_F")[1]
            a_n += 1
            a_dis += T.K.dfs_crosscheck(xs, hyp, L, s1, s2, F) == "CONSISTENT"
    rng = random.Random(SEED)
    b_dis = 0
    picks = []
    for _ in range(50):
        r = rng.choice(agg["routes"])
        key = rng.choice(sorted(r["part_b"]["cells"]))
        conv_s, p_s = key.split("|p=")
        conv = next(c for c in T.SF.CONVENTIONS if "_".join(map(str, c)) == conv_s)
        p = None if p_s == "any" else int(p_s)
        hyp_y = [obs.get(perms[r["route"]][j]) for j in range(97)]
        mine = r["part_b"]["cells"][key]
        ref = T.RF.check(ct, hyp_y, conv, p)
        b_dis += (mine == "OPEN") != (ref == "OPEN")
        picks.append({"route": r["route"], "cell": key, "x112": mine, "ref": ref})
    rep = {"round": "R128", "partA_cells_rechecked": a_n, "partA_disagreements": a_dis,
           "partB_cells_rechecked": 50, "partB_disagreements": b_dis, "partB_picks": picks,
           "stop": a_dis > 0 or b_dis > 0}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({k: v for k, v in rep.items() if k != "partB_picks"}))


if __name__ == "__main__":
    main()
