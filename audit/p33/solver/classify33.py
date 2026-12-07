#!/usr/bin/env python3
"""P33 classifier and abstention (SOLVER role). Turns pilot features into an answers file.

Calibration uses development data only:
  null statistics  per family f, the mean and spread of f's best score on two kinds of nonsense:
                     random   development N1/N2 challenges (flat letter frequencies);
                     shuffled development-pool windows with their letters shuffled (make_shuffled.py: English letter
                              frequencies, no English order, like an out-of-menu transposition or a K3 window).
                   A family's z is the SMALLER of its z against the two nulls, so it must beat both kinds of nonsense
                   (families with many free values reach high scores on nonsense, and are discounted by it);
  decision         label = family with the largest z, if that z >= z_min; else ABSTAIN;
  confidence       Phi((z_best - z_min) / 2) * margin factor, where the margin factor drops toward 0 when a second
                   family is within `margin` z units (two families explaining one ciphertext equally well is not a
                   confident identification).
  nesting          a routed keyword (D4) can reproduce a periodic one (D1) exactly; when D4's score exceeds D1's by
                   at most NEST_EPS per quadgram, D4 adds nothing and is set aside, so the simpler family is named
                   (pilot: on true D1 about half the D4 scores are within 0.04 of D1; true D4 beats D1 by >= 0.5).

  python3 -I audit/p33/solver/classify33.py calibrate FEATURES.jsonl TRUTH.json OUT_CAL.json [SHUFFLED_FEATURES.jsonl]
  python3 -I audit/p33/solver/classify33.py answer FEATURES.jsonl CAL.json OUT_ANSWERS.json [O1.jsonl ...]
"""
import json
import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lm33 as L  # noqa: E402

FAMS = ("D1", "D2", "D3", "D4", "O3", "O1")
NESTED = (("D1", "D4"),)            # (simpler family, family that can reproduce it)
NEST_EPS = 0.05
SIMPLER = {"D2": 0, "D1": 1, "D3": 2, "D4": 3, "O3": 4, "O1": 5}


def o1_candidate(r):
    b = r["best"]
    conv = b["convention"]
    a, mode = conv.split("_")
    p, k = b["plaintext"], b["key"]
    s = (L.qscore(L.to_int(p)) + L.qscore(L.to_int(k))) / (2 * (len(p) - 3))
    return {"family": "O1", "score": float(s), "plaintext": p,
            "claim": {"family": "O1", "alphabet": "KA" if a == "KRY" else "AZ", "mode": mode, "key_text": k}}


def family_cands(row, omit_penalty=None):
    """One candidate per family. Omission variants (D1O, D4O) carry one extra free parameter and replace the plain
    candidate only when they beat it by more than omit_penalty (per quadgram), calibrated on development data."""
    c = dict(row["cands"])
    pen = omit_penalty or {}
    if "D1W" in c:
        if c["D1W"]["score"] > c["D1"]["score"]:
            c["D1"] = c["D1W"]
        del c["D1W"]
    for base, om in (("D1", "D1O"), ("D4", "D4O")):
        if om in c:
            if c[om]["score"] - pen.get(base, 0.0) > c[base]["score"]:
                c[base] = dict(c[om], omission=True)
            del c[om]
    if "o1" in row:
        c["O1"] = o1_candidate(row["o1"])
    return c


def null_stats(values):
    out = {}
    for f, v in values.items():
        if len(v) >= 5:
            out[f] = {"mean": statistics.fmean(v), "sd": max(statistics.pstdev(v), 1e-3), "n": len(v), "max": max(v)}
    return out


def calibrate(features, truth, z_min=4.0, margin=2.0, q=0.95, shuffled=()):
    recs = {r["id"]: r for r in truth["truths"]}
    fam_of = {k: r["family"] for k, r in recs.items()}
    # omission penalty: the q-quantile of the omission variant's gain on records that have no omission
    pen = {}
    for base, om, alt in (("D1", "D1O", "D1W"), ("D4", "D4O", None)):
        gains = []
        for row in features:
            r = recs[row["id"]]
            if om in row["cands"] and r["condition"] != "error:omit":
                plain = max(row["cands"][base]["score"], row["cands"][alt]["score"] if alt else -1e9)
                gains.append(row["cands"][om]["score"] - plain)
        if gains:
            gains.sort()
            pen[base] = gains[min(len(gains) - 1, int(q * len(gains)))]
    nulls = {f: [] for f in FAMS}
    for row in features:
        if fam_of[row["id"]] in ("N1", "N2"):
            for f, cand in family_cands(row, pen).items():
                nulls[f].append(cand["score"])
    shuf = {f: [] for f in FAMS}
    for row in shuffled:
        for f, cand in family_cands(row, pen).items():
            shuf[f].append(cand["score"])
    return {"schema": "p33-cal-v2", "null": null_stats(nulls), "null_shuffled": null_stats(shuf), "z_min": z_min,
            "margin": margin, "omit_penalty": pen}


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def answer_one(row, cal):
    cands = family_cands(row, cal.get("omit_penalty"))
    for simple, general in NESTED:
        if simple in cands and general in cands and cands[general]["score"] - cands[simple]["score"] <= NEST_EPS:
            del cands[general]
    zs = {}
    for f, cand in cands.items():
        z = [(cand["score"] - st["mean"]) / st["sd"] for st in (cal["null"].get(f), cal.get("null_shuffled", {}).get(f))
             if st]
        if z:
            zs[f] = min(z)
    if not zs:
        return {"id": row["id"], "family": "ABSTAIN", "confidence": 0.0}
    order = sorted(zs, key=lambda f: (-zs[f], SIMPLER[f]))
    best = order[0]
    zb = zs[best]
    z2 = zs[order[1]] if len(order) > 1 else -1e9
    out = {"id": row["id"], "ranking": order[:3], "z": {f: round(v, 3) for f, v in zs.items()}}
    if zb < cal["z_min"]:
        out.update({"family": "ABSTAIN", "confidence": 0.0})
        return out
    marg = min(1.0, max(0.0, (zb - z2) / cal["margin"]))
    conf = phi((zb - cal["z_min"]) / 2.0) * marg
    cand = cands[best]
    out.update({"family": best, "confidence": round(conf, 4), "plaintext": cand["plaintext"], "claim": cand["claim"]})
    return out


def load_features(path, o1_files=()):
    feats = [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
    byid = {r["id"]: r for r in feats}
    for f in o1_files:
        for line in Path(f).read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if r["id"] in byid:
                    byid[r["id"]]["o1"] = r
    return feats


def main():
    mode = sys.argv[1]
    feats = load_features(sys.argv[2])
    if mode == "calibrate":
        truth = json.loads(Path(sys.argv[3]).read_text())
        shuffled = load_features(sys.argv[5]) if len(sys.argv) > 5 else ()
        cal = calibrate(feats, truth, shuffled=shuffled)
        Path(sys.argv[4]).write_text(json.dumps(cal, indent=1, sort_keys=True) + "\n")
        print(json.dumps({"random": cal["null"], "shuffled": cal["null_shuffled"]}, indent=1))
    elif mode == "answer":
        cal = json.loads(Path(sys.argv[3]).read_text())
        ans = {"schema": "p33-answers-v1", "solver": "p33-dev-solver-v2", "answers": [answer_one(r, cal) for r in feats]}
        Path(sys.argv[4]).write_text(json.dumps(ans, indent=1, sort_keys=True) + "\n")
    else:
        raise SystemExit("mode must be calibrate or answer")


if __name__ == "__main__":
    main()
