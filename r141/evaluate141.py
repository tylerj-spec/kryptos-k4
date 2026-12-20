#!/usr/bin/env python3
"""R141 evaluation (Amendment 1 verdicts). Reads r141/k4/TARGET.json after its freeze; writes r141/eval/EVALUATION.json.
Rows: family x mode (x check band 3+ for F13; x lag with >= 3 usable equations for F17; F14 total over 12 settings).
EXCLUSION_STANDS: K4 count 0. EXCLUSION_WEAKENED: K4 > 0 and <= the maximum over the 200 shuffles.
ABOVE_CHANCE: K4 strictly above the maximum of the 200 shuffles. Amendment 2: if the main autokey search hit its node
cap on K4 (UNKNOWN > 0), no F17 row of that variant may be EXCLUSION_STANDS (UNDECIDED_UNKNOWN instead). Counts only."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def verdict(k4, shuf):
    if k4 == 0:
        return "EXCLUSION_STANDS"
    return "ABOVE_CHANCE" if k4 > max(shuf) else "EXCLUSION_WEAKENED"


def row(k4, shuf):
    s = sorted(shuf)
    hist = {}
    for x in s:
        hist[str(x)] = hist.get(str(x), 0) + 1
    return {"k4": k4, "shuffles_used": len(s), "shuffle_max": s[-1], "shuffle_p99": s[int(0.99 * (len(s) - 1))],
            "shuffles_ge_k4": sum(x >= k4 for x in s), "shuffle_hist": hist, "verdict": verdict(k4, s)}


def main():
    tp = HERE / "k4/TARGET.json"
    frozen = (HERE / "k4/FROZEN.sha256").read_text().split()[0]
    if hashlib.sha256(tp.read_bytes()).hexdigest() != frozen:
        raise SystemExit("TARGET.json does not match its freeze")
    t = json.loads(tp.read_text())["counts"]
    k4 = t["K4"]
    sh = [v for k, v in sorted(t.items()) if k != "K4"]
    ev = {"schema": "r141-eval-v1", "target_sha256": frozen, "rows": {}}
    for md in ("E0", "DROP", "X-1", "X+1", "X-2", "X+2", "Y-1", "Y+1"):
        ev["rows"][f"F13/{md}/3+"] = row(k4["F13"][md]["3+"], [s["F13"][md]["3+"] for s in sh])
    for md in ("E0", "DROP", "X-1", "X+1", "X-2", "X+2"):
        ev["rows"][f"F14/{md}"] = row(k4["F14"][md], [s["F14"][md] for s in sh])
    ev["shuffles_with_autokey_cap_hits"] = {}
    for var in ("F17a", "F17b"):
        eqs = k4[var]["equations_by_lag"]
        clean = [s for s in sh if s[var]["UNKNOWN"] == 0]     # Amendment 3: capped shuffles leave the null
        ev["shuffles_with_autokey_cap_hits"][var] = len(sh) - len(clean)
        for md in ("E0", "DROP", "SLIP_drop", "SLIP_insert"):
            for L in range(1, 97):
                if eqs[L] >= 3:
                    r_ = row(k4[var]["by_lag"][md][L], [s[var]["by_lag"][md][L] for s in clean])
                    if (k4[var]["UNKNOWN"] > 0 and r_["verdict"] == "EXCLUSION_STANDS") or len(sh) - len(clean) > 10:
                        r_["verdict"] = "UNDECIDED_UNKNOWN"   # Amendments 2-3: a capped search decides nothing
                    ev["rows"][f"{var}/{md}/L{L}"] = r_
    # comparison with the old rows (A1.5): F13 E0 3+ by m, F14 E0, F17 E0 by lag
    ev["old_rows"] = {
        "L13_F13_E0_3plus_feasible_by_m": k4["F13"]["E0_3plus_by_m"],
        "L14_F14_E0_feasible_settings": k4["F14"]["E0"],
        "L17_F17a_E0_feasible_lags_1_67": [L for L in range(1, 68) if k4["F17a"]["by_lag"]["E0"][L]],
        "L17_F17b_E0_feasible_lags_1_67": [L for L in range(1, 68) if k4["F17b"]["by_lag"]["E0"][L]]}
    summ = {}
    for name, r in ev["rows"].items():
        fam = name.split("/")[0] + "/" + name.split("/")[1]
        summ.setdefault(fam, {}).setdefault(r["verdict"], 0)
        summ[fam][r["verdict"]] += 1
    ev["summary"] = summ
    (HERE / "eval").mkdir(exist_ok=True)
    (HERE / "eval/EVALUATION.json").write_text(json.dumps(ev, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"summary": summ, "old_rows": ev["old_rows"]}, indent=1))


if __name__ == "__main__":
    main()
