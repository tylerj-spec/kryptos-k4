#!/usr/bin/env python3
"""P38 detail report for every confidently named challenge (additive; written before any P38-ext answers exist).

It does not change the registered P38 scoring (score_near.py). For each challenge the frozen solver named with an
in-menu family at confidence >= c*, it records what the construction-first handoff (11 Dec, §1 B) asks to see:
  - confidence, the full claim and the 97-letter agreement with the truth, with a position-by-position match string;
  - for an O3 claim, the letters right in each lag-block (block b = positions b*lag .. b*lag+lag-1), which shows the
    alternating-block pattern a key-shifted autokey produces (P38-dev R0073);
  - whether the claim's forward witness holds, and why that is not evidence: an O3 claim re-encrypts its own
    decryption exactly, whatever the true construction.

Usage: python3 -I audit/p38/report_false.py --challenges C.json --truth T.json --answers A.json --out OUT.json
       [--truth-sha256 FILE]
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_near as SN  # noqa: E402  (registered P38 scorer: same equivalence rule and witness)


def blocks(sol, true, lag):
    out = []
    for b in range(0, SN.N, lag):
        seg = range(b, min(b + lag, SN.N))
        out.append({"start": b, "end": seg[-1], "right": sum(sol[i] == true[i] for i in seg), "len": len(seg)})
    return out


def report(challenges, truth, answers):
    cts = {x["id"]: x["ciphertext"] for x in challenges["challenges"]}
    tr = {x["id"]: x for x in truth["truths"]}
    c_star = float(answers["c_star"])
    rows = []
    for a in sorted(answers["answers"], key=lambda x: x["id"]):
        lab, conf = a.get("family", "ABSTAIN"), float(a.get("confidence", 0.0))
        if lab not in SN.IN_MENU or conf < c_star:
            continue
        t = tr[a["id"]]
        sol, true = a.get("plaintext") or "", t.get("plaintext") or ""
        letters = SN.agree(sol, true)
        row = {"id": a["id"], "construction": t.get("construction", "?"), "true_params": t.get("params"),
               "label": lab, "confidence": conf, "claim": a.get("claim"), "letters": letters,
               "reading": "equivalent" if letters >= SN.EQUIV_MIN_LETTERS else "false",
               "match": "".join("|" if x == y else "." for x, y in zip(sol, true)) if sol and true else None,
               "solver_plaintext": sol, "true_plaintext": true,
               "witness": SN.witness(a, cts[a["id"]]),
               "witness_note": "re-encrypts the claim's own decryption; consistency only, not evidence of the "
                               "true construction or plaintext"}
        lag = (a.get("claim") or {}).get("lag")
        if lab == "O3" and lag and sol and true:
            row["lag_blocks"] = blocks(sol, true, int(lag))
        rows.append(row)
    return {"schema": "p38-detail-v1", "c_star": c_star, "n_named": len(rows),
            "n_false": sum(r["reading"] == "false" for r in rows), "rows": rows}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--challenges", required=True)
    ap.add_argument("--truth", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--truth-sha256")
    a = ap.parse_args(argv)
    if a.truth_sha256:
        want = Path(a.truth_sha256).read_text().split()[0].strip().lower()
        if SN.sha(a.truth) != want:
            raise SystemExit("truth file does not match the committed sha256; nothing reported")
    ch, tr, an = (json.loads(Path(p).read_text()) for p in (a.challenges, a.truth, a.answers))
    if an.get("challenges_sha256") != SN.sha(a.challenges):
        raise SystemExit("answers were not made from these challenges")
    res = report(ch, tr, an)
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    print(f"P38 detail: {res['n_named']} named, {res['n_false']} false")
    for r in res["rows"]:
        bl = " ".join(f"{b['right']}/{b['len']}" for b in r.get("lag_blocks", []))
        print(f"  {r['id']} {r['label']} conf {r['confidence']:.4f} letters {r['letters']}/97 {r['reading']}"
              f" witness {r['witness']}" + (f" blocks {bl}" if bl else ""))


if __name__ == "__main__":
    main()
