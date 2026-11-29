#!/usr/bin/env python3
"""R123 selection (PREREGISTRATION section 4): from r123/dev/RESULTS.json, components A (S105) and B (S120 + QV) and
pick rules P1 (higher D4-table score among witnessed outputs; ties to A) and P2 (the same under QV); eligible if
U >= 90 >= A's - 2; dev score = U exact + G >= 90; ties to P1; targets G >= 90 >= max(20, A's + 10), U >= 90 >= A's - 2,
U exact >= A's - 2. Usage: python3 -I r123/select123.py RESULTS.json OUT.json"""
import json
import sys
from pathlib import Path

RULES = {"P1": "D4", "P2": "QV"}
ORDER = ["P1", "P2"]


def pick(row, judge):
    cands = [k for k in ("A", "B_") if row[k]["witness_ok"]]
    if not cands:
        return None
    return max(cands, key=lambda k: (row[k]["judge"][judge], k == "A"))


def outcome(row, cid):
    if cid in ("A", "B_"):
        k = cid if row[cid]["witness_ok"] else None
    else:
        k = pick(row, RULES[cid])
    n = row[k]["letters"] if k else 0
    return {"picked": k, "letters": n, "ge90": n >= 90, "exact": n == 97}


def summary(rows, cid):
    s = {}
    for f in ("U", "G"):
        o = [outcome(r, cid) for r in rows if r["form"] == f]
        s[f] = {"plants": len(o), "ge90": sum(x["ge90"] for x in o), "exact": sum(x["exact"] for x in o),
                "picked_B": sum(x["picked"] == "B_" for x in o), "none_witnessed": sum(x["picked"] is None for x in o)}
    return s


def main():
    rows = json.loads(Path(sys.argv[1]).read_text())["rows"]
    out = Path(sys.argv[2])
    S = {cid: summary(rows, cid) for cid in ("A", "B_", "P1", "P2")}
    a = S["A"]
    for cid in ORDER:
        S[cid]["eligible"] = S[cid]["U"]["ge90"] >= a["U"]["ge90"] - 2
        S[cid]["dev_score"] = S[cid]["U"]["exact"] + S[cid]["G"]["ge90"]
    elig = [c for c in ORDER if S[c]["eligible"]]
    best = max(elig, key=lambda c: (S[c]["dev_score"], -ORDER.index(c))) if elig else None
    targets = None
    if best:
        b = S[best]
        targets = {"G_ge90_at_least_max(20,A+10)": b["G"]["ge90"] >= max(20, a["G"]["ge90"] + 10),
                   "U_ge90_at_least_A-2": b["U"]["ge90"] >= a["U"]["ge90"] - 2,
                   "U_exact_at_least_A-2": b["U"]["exact"] >= a["U"]["exact"] - 2}
    verdict = "DEV_PASS" if targets and all(targets.values()) else "NO_DEV_PASS"
    rep = {"configs": S, "selected": best, "targets": targets, "verdict": verdict}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"selected": best, "targets": targets, "verdict": verdict,
                      "table": {c: (S[c]["U"]["exact"], S[c]["U"]["ge90"], S[c]["G"]["ge90"]) for c in S}}))


if __name__ == "__main__":
    main()
