#!/usr/bin/env python3
"""R142 evaluation. Reads r142/k4/TARGET.json after its freeze; writes r142/eval/EVALUATION.json.
Rows: 12 keyed variants x 4 modes, plus a per-mode TOTAL. EXCLUSION_STANDS: K4 count 0. EXCLUSION_WEAKENED: 0 < K4 <=
the maximum over the 200 shuffles. ABOVE_CHANCE: K4 strictly above every shuffle. Each row reports the permutation p
(1 + #shuffles >= K4) / 201 and the shuffle histogram. Counts only."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    tp = HERE / "k4/TARGET.json"
    if hashlib.sha256(tp.read_bytes()).hexdigest() != (HERE / "k4/FROZEN.sha256").read_text().split()[0]:
        raise SystemExit("TARGET.json does not match its freeze")
    t = json.loads(tp.read_text())["counts"]
    k4, sh = t["K4"], [v for k, v in sorted(t.items()) if k != "K4"]
    rows = {}
    for mode, row in k4.items():
        for var, n in row.items():
            s = sorted(x[mode][var] for x in sh)
            hist = {}
            for x in s:
                hist[str(x)] = hist.get(str(x), 0) + 1
            ge = sum(x >= n for x in s)
            rows[f"{mode}/{var}"] = {"k4": n, "shuffle_max": s[-1], "shuffles_ge_k4": ge, "perm_p": round((1 + ge) / (len(s) + 1), 4),
                                     "shuffle_hist": hist,
                                     "verdict": "EXCLUSION_STANDS" if n == 0 else ("ABOVE_CHANCE" if n > s[-1] else "EXCLUSION_WEAKENED")}
    summ = {}
    for r in rows.values():
        summ[r["verdict"]] = summ.get(r["verdict"], 0) + 1
    ev = {"schema": "r142-eval-v1", "target_sha256": hashlib.sha256(tp.read_bytes()).hexdigest(), "rows": rows, "summary": summ}
    (HERE / "eval").mkdir(exist_ok=True)
    (HERE / "eval/EVALUATION.json").write_text(json.dumps(ev, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"summary": summ, "totals": {k: v for k, v in rows.items() if k.endswith("/TOTAL")}}, indent=1))


if __name__ == "__main__":
    main()
