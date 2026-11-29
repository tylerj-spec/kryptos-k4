#!/usr/bin/env python3
"""R122 selection (PREREGISTRATION section 3): V1 from r120/dev/RESULTS_V1.json (identical plants and seeds); D1-D3 (and
at most one disclosed D4) from r122/dev/; dev score = U exact + G >= 90 among configurations with U >= 90 >= 31/40; ties
to the earlier; dev targets G >= 90 >= 20/40, U >= 90 >= 31/40, U exact >= 13/40. Usage: python3 -I r122/select122.py OUT.json"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ORDER = ["D1", "D2", "D3", "D4"]


def summ(path):
    r = json.loads(Path(path).read_text())
    s = r["summary"]
    return {"config": r["config"], "U_exact": s["U"]["exact"], "U_ge90": s["U"]["ge90"], "G_ge90": s["G"]["ge90"],
            "dev_score": s["U"]["exact"] + s["G"]["ge90"],
            "witness_failures": s["U"]["witness_failures"] + s["G"]["witness_failures"]}


def main():
    out = Path(sys.argv[1])
    rows = {"V1": summ(ROOT / "r120/dev/RESULTS_V1.json")}
    for cid in ORDER:
        p = HERE / f"dev/RESULTS_{cid}.json"
        if p.exists():
            rows[cid] = summ(p)
    for cid, r in rows.items():
        r["eligible"] = cid != "V1" and r["U_ge90"] >= 31
    elig = [c for c in ORDER if c in rows and rows[c]["eligible"]]
    best = max(elig, key=lambda c: (rows[c]["dev_score"], -ORDER.index(c))) if elig else None
    b = rows.get(best)
    targets = None if b is None else {"G_ge90_at_least_20": b["G_ge90"] >= 20, "U_ge90_at_least_31": b["U_ge90"] >= 31,
                                      "U_exact_at_least_13": b["U_exact"] >= 13}
    verdict = "DEV_PASS" if targets and all(targets.values()) else "NO_DEV_PASS"
    rep = {"configs": rows, "selected": best, "targets": targets, "verdict": verdict}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"selected": best, "targets": targets, "verdict": verdict,
                      "table": {c: (r["U_exact"], r["U_ge90"], r["G_ge90"]) for c, r in rows.items()}}))


if __name__ == "__main__":
    main()
