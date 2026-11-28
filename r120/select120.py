#!/usr/bin/env python3
"""R120 selection (PREREGISTRATION section 3): reads the frozen configuration results in r120/dev/, applies the
registered rule (dev score = exact under U + >=90 under G, among configurations whose U >=90 is at most 5 points below
V1's; ties to the simpler, i.e. earlier, configuration) and the dev targets. Usage: python3 -I r120/select120.py OUT.json"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = ["V1", "C0", "C1", "C2", "C3", "C4", "C5", "C6"]


def main():
    out = Path(sys.argv[1])
    res = {}
    for cid in ORDER:
        p = HERE / f"dev/RESULTS_{cid}.json"
        if p.exists():
            res[cid] = json.loads(p.read_text())
    v1 = res["V1"]["summary"]
    n = v1["U"]["plants"]
    rows = {}
    for cid, r in res.items():
        s = r["summary"]
        ok = s["U"]["ge90"] >= v1["U"]["ge90"] - 0.05 * n
        rows[cid] = {"config": r["config"], "U_exact": s["U"]["exact"], "U_ge90": s["U"]["ge90"],
                     "G_ge90": s["G"]["ge90"], "G_exact": s["G"]["exact"], "dev_score": r["dev_score"],
                     "eligible": ok, "witness_failures": s["U"]["witness_failures"] + s["G"]["witness_failures"]}
    elig = [c for c in ORDER if c in rows and c != "V1" and rows[c]["eligible"]]
    best = max(elig, key=lambda c: (rows[c]["dev_score"], -ORDER.index(c))) if elig else None
    b = rows.get(best)
    targets = None if b is None else {
        "U_exact_plus_10_points": b["U_exact"] >= rows["V1"]["U_exact"] + 0.10 * n,
        "G_ge90_at_least_50pct": b["G_ge90"] >= 0.50 * n,
        "U_ge90_within_5_points": b["U_ge90"] >= rows["V1"]["U_ge90"] - 0.05 * n}
    verdict = "DEV_PASS" if targets and all(targets.values()) else "NO_DEV_PASS"
    rep = {"configs": rows, "selected": best, "targets": targets, "verdict": verdict}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"selected": best, "targets": targets, "verdict": verdict,
                      "table": {c: (r["U_exact"], r["U_ge90"], r["G_ge90"], r["dev_score"]) for c, r in rows.items()}}))


if __name__ == "__main__":
    main()
