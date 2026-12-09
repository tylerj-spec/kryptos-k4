#!/usr/bin/env python3
"""P37 step 1: apply the registered clue-free lag-scope rule (DESIGN.md §4) to lagscope.py's output.

Usage: python3 -I audit/p37/apply_step1.py LAGSCOPE.json OUT.json

Recounts every lag from the per-window rows (the script's own summary is checked against the recount, not trusted),
then applies the rule fixed in DESIGN.md §4 before the run:

    lag L is in the clue-free scope iff  exact >= 12 of 16  and  above <= 2 of 16

where "exact" is 97/97 letters and "above" means a wrong text scored at least as high as the truth.
No ledger, crib or K4 input is read.
"""
import json
import sys
from pathlib import Path

SEED = "P37_DEV_SEED_LAGSCOPE"
REPS = 16
EXACT_MIN = 12
ABOVE_MAX = 2


def ranges(lags):
    out, run = [], []
    for x in lags:
        if run and x != run[-1] + 1:
            out.append(run)
            run = []
        run.append(x)
    if run:
        out.append(run)
    return ",".join(f"{r[0]}-{r[-1]}" if len(r) > 1 else str(r[0]) for r in out)


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    d = json.loads(src.read_text())
    assert d["schema"] == "p37-lagscope-v1", d["schema"]
    assert d["seed"] == SEED, f"not the registered seed: {d['seed']}"
    assert d["reps"] == REPS, d["reps"]
    lags = sorted({r["lag"] for r in d["rows"]})
    assert lags == list(range(1, 49)), "registered run covers lags 1-48"
    table = []
    for lag in lags:
        rs = [r for r in d["rows"] if r["lag"] == lag]
        assert sorted(r["rep"] for r in rs) == list(range(REPS)), f"lag {lag}: reps incomplete"
        exact = sum(r["letters"] == 97 for r in rs)
        above = sum(bool(r["above"]) for r in rs)
        letters = sorted(r["letters"] for r in rs)
        s = next(x for x in d["summary"] if x["lag"] == lag)
        assert (s["n"], s["exact"], s["above"]) == (len(rs), exact, above), f"lag {lag}: summary disagrees with rows"
        table.append({"lag": lag, "n": len(rs), "exact": exact, "above": above,
                      "min_letters": letters[0], "median_letters": letters[len(letters) // 2],
                      "in_scope": exact >= EXACT_MIN and above <= ABOVE_MAX})
    scope = [t["lag"] for t in table if t["in_scope"]]
    res = {"schema": "p37-step1-v1", "source_sha256": __import__("hashlib").sha256(src.read_bytes()).hexdigest(),
           "rule": f"exact >= {EXACT_MIN}/{REPS} and above <= {ABOVE_MAX}/{REPS}",
           "scope": scope, "scope_ranges": ranges(scope), "n_in_scope": len(scope), "table": table}
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(f"P37 step 1: {len(scope)} lags in the clue-free scope: {res['scope_ranges'] or 'none'}")
    for t in table:
        print(f"  lag {t['lag']:2d}: exact {t['exact']:2d}/16 above {t['above']:2d}/16 "
              f"median {t['median_letters']:2d} min {t['min_letters']:2d} {'IN' if t['in_scope'] else '-'}")


if __name__ == "__main__":
    main()
