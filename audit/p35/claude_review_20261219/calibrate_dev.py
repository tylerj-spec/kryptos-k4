#!/usr/bin/env python3
"""P35 development calibration of the whole-text rule W (wholetext.py). Development data only: reads no K4
ciphertext, no published K4 letter and no acceptance (a1, x2) file.

True English (should pass):   rehearsal-1 truths (revealed seed), P38-dev truths, K1-K3 97-letter windows.
                              Each true text is scored at every O3 lag 24-33 and its worst lag is kept.
False readings (should fail): the frozen solver's O3 decode of every non-O3 challenge in P33 dev sets 3 and 4,
                              of the 80 shuffled-English windows, and P38-dev's one confident false O3 (R0073).
  python3 -I audit/p35/claude_review_20261219/calibrate_dev.py LM6.bin OUT.json
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "audit" / "p33"))
import wholetext as W  # noqa: E402
import lm33 as L  # noqa: E402
import sealing as S  # noqa: E402

LAGS = range(24, 34)


def true_texts():
    out = []
    r = ROOT / "audit/p33/acceptance/rehearsal-1"
    seed = S.seed_from_hex((r / "SEED_REVEAL.txt").read_text())
    for t in json.loads(S.unseal(seed, (r / "truth.sealed").read_bytes()))["truths"]:
        if isinstance(t.get("plaintext"), str) and len(t["plaintext"]) == 97:
            out.append(("rehearsal1", t["condition"], t["id"], t["plaintext"]))
    for t in json.loads((ROOT / "audit/p38/dev/truth.json").read_text())["truths"]:
        if isinstance(t.get("plaintext"), str) and len(t["plaintext"]) == 97:
            out.append(("p38dev", t["condition"], t["id"], t["plaintext"]))
    k = (ROOT / "k4kit/data/k1k3_plaintext.txt").read_text().strip()
    i = k.find("SLOWLYDESPARATLY")
    if i > 0 and k[i:].startswith(k[i:i + 336]) and k[i + 336:] == k[i:i + 336]:
        k = k[:i + 336]                       # the file holds K3 twice (ledger note on R40-R42); keep one copy
    for s in range(0, len(k) - 96, 8):
        out.append(("k1k3", "sanborn", f"K{s}", k[s:s + 97]))
    return out


def false_readings():
    out = []
    for dev in ("dev3", "dev4"):
        fam = {r["id"]: r["family"] for r in json.loads((ROOT / f"audit/p33/pilot/{dev}/evaluation.json")
                                                         .read_text())["evaluation"]["rows"]}
        for line in (ROOT / f"audit/p33/pilot/{dev}/features.jsonl").read_text().splitlines():
            r = json.loads(line)
            o3 = r["cands"].get("O3")
            if o3 and fam[r["id"]] != "O3":
                out.append((dev, fam[r["id"]], r["id"], o3["plaintext"], o3["claim"]["lag"]))
    for line in (ROOT / "audit/p33/pilot/shuffled_features.jsonl").read_text().splitlines():
        r = json.loads(line)
        o3 = r["cands"]["O3"]
        out.append(("shuffled", "shuffled", r["id"], o3["plaintext"], o3["claim"]["lag"]))
    for a in json.loads((ROOT / "audit/p38/dev/answers.json").read_text())["answers"]:
        if a["family"] == "O3":
            out.append(("p38dev", "R07_ptak_shift", a["id"], a["plaintext"], a["claim"]["lag"]))
    return out


def main():
    lm = L.LM6(sys.argv[1])
    res = {"true": [], "false": []}
    for src, cond, cid, text in true_texts():
        worst = None
        for lag in LAGS:
            bs, whole = W.block_scores(lm, text, lag)
            if worst is None or min(bs) < worst[0]:
                worst = (min(bs), lag)
        res["true"].append({"src": src, "cond": cond, "id": cid, "min_block": worst[0], "worst_lag": worst[1],
                            "whole": W.block_scores(lm, text, 24)[1]})
    for src, fam, cid, text, lag in false_readings():
        bs, whole = W.block_scores(lm, text, lag)
        res["false"].append({"src": src, "family": fam, "id": cid, "lag": lag, "min_block": min(bs), "whole": whole,
                             "blocks": bs})
    res["table"] = table(res)
    res["false_max_min_block"] = max(r["min_block"] for r in res["false"])
    Path(sys.argv[2]).write_text(json.dumps(res, indent=1))
    for row in res["table"]:
        print(row)
    for k in ("true", "false"):
        mb = np.array([r["min_block"] for r in res[k]])
        wh = np.array([r["whole"] for r in res[k]])
        print(k, len(mb), "min_block pct 0/1/5/50/95/99/100:",
              np.round(np.percentile(mb, [0, 1, 5, 50, 95, 99, 100]), 3),
              "whole pct 0/1/50/99/100:", np.round(np.percentile(wh, [0, 1, 50, 99, 100]), 3))


def table(res, thresholds=(-1.05, -1.10, -1.15, -1.20)):
    import collections
    rows = []
    for t in thresholds:
        g = collections.defaultdict(lambda: [0, 0])
        for r in res["true"]:
            k = "K1-K3" if r["src"] == "k1k3" else r["cond"]
            g[k][0] += r["min_block"] >= t
            g[k][1] += 1
        f = sum(r["min_block"] >= t for r in res["false"])
        rows.append({"t_block": t, "false_pass": [f, len(res["false"])], "true_pass": {k: v for k, v in sorted(g.items())}})
    return rows


if __name__ == "__main__":
    main()
