#!/usr/bin/env python3
"""R127 sealed gate (PREREGISTRATION section 3; before any K4 input; reads no K4 file and no published letter).
Eight fresh development plants (seed 1270901; U for even k, G for odd k; Tom Sawyer when k // 2 is even, else the
Carter first half; cell CELLS[(7k + 5) % 20]; no 20-letter run shared with R120, R123, R124-calibration, R125-gate
or R126-gate plants) and four nulls (two uniform random, two shuffles of plants 0 and 1), each through S123's full
20-cell search (seeds A 1270902 * 1000 + k, B 1270903 * 1000 + k). GO if >= 6/8 plants are detected (true cell on
top, T >= theta) AND >= 4/8 are recovered (also >= 90/97), every null is below theta and every picked output is
witnessed. Usage: python3 -I r127/gate127.py OUT.json"""
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "r124")]
import common127 as K  # noqa: E402
import s123 as X  # noqa: E402

SEED_PLANTS, SEED_A, SEED_B, WORKERS = 1270901, 1270902, 1270903, 3


def grams_used():
    grams = X.used_grams()
    for path in ("r124/calib/CALIBRATION.json", "r125/holdout/GATE.json", "r126/holdout/GATE.json"):
        for r in json.loads((ROOT / path).read_text())["rows"]:
            if r["kind"] == "plant":
                grams.update(r["pt"][i:i + X.NGRAM] for i in range(len(r["pt"]) - X.NGRAM + 1))
    return grams


def items():
    ts, cf = X.D.dev_tokens()
    grams = grams_used()
    rng = random.Random(SEED_PLANTS)
    out = []
    for k in range(8):
        kind = "U" if k % 2 == 0 else "G"
        toks, src = (ts, "tom_sawyer") if (k // 2) % 2 == 0 else (cf, "carter_first_half")
        b, L, sig = X.C.CELLS[(7 * k + 5) % 20]
        forms = X.window(rng, toks, ("U", "G"), reject=lambda f: X.shares(f, grams))
        s1, s2, A, c, primer = X.cipher_params(rng, sig, L)
        pt = forms[kind]
        out.append({"kind": "plant", "form": kind, "source": src, "B": b, "L": L, "sigma": sig, "pt": pt,
                    "ct": X.encrypt(pt, b, L, s1, s2, A, c, primer)})
    for _ in range(2):
        out.append({"kind": "random", "ct": "".join(rng.choice(X.AZ) for _ in range(97))})
    for k in (0, 1):
        lst = list(out[k]["ct"])
        rng.shuffle(lst)
        out.append({"kind": "shuffle", "of": k, "ct": "".join(lst)})
    return out


def run(job):
    k, it = job
    o = X.full_search(it["ct"], SEED_A * 1000 + k, SEED_B * 1000 + k, pt=it.get("pt"))
    row = {"item": k, **it, **o}
    if it["kind"] == "plant":
        row["right_cell"] = o["top_cell"] == [it["B"], it["L"], it["sigma"]]
    return row


def verdict(rows, th):
    plants = [r for r in rows if r["kind"] == "plant"]
    nulls = [r for r in rows if r["kind"] != "plant"]
    det = [r["item"] for r in plants if r["right_cell"] and r["T"] >= th]
    rec = [r["item"] for r in plants if r["item"] in det and r.get("top_letters", 0) >= 90]
    checks = {"plants_detected_at_least_6_of_8": len(det) >= 6,
              "plants_recovered_at_least_4_of_8": len(rec) >= 4,
              "nulls_below_theta": all(r["T"] < th for r in nulls),
              "picked_outputs_witnessed": all(c["pick"] is None or c["srch" + c["pick"]]["witness_ok"]
                                              for r in rows for c in r["cells"])}
    return det, rec, checks, "GO" if all(checks.values()) else "NO-GO"


def main():
    import multiprocessing as mp
    out = Path(sys.argv[1])
    K.need(not out.exists(), "output exists; no overwrite or retry")
    K.verify_manifest("r127/PROTOCOL.sha256")
    src = K.verify_manifest("r127/SOURCE.sha256")
    th = K.theta()
    X.load()
    t0 = time.time()
    with mp.get_context("fork").Pool(WORKERS) as pool:
        rows = list(pool.imap(run, list(enumerate(items()))))
    det, rec, checks, gv = verdict(rows, th)
    rep = {"round": "R127", "status": "COMPLETE", "theta": th, "plants_detected": det, "plants_recovered": rec,
           "checks": checks,
           "gate_verdict": gv, "witness_failures_any_search": sum(r["witness_failures"] for r in rows),
           "source_sha256": {k.split("/")[-1]: v for k, v in src.items()}, "rows": rows,
           "wall_s": round(time.time() - t0, 2)}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    summary = [(r["kind"], r.get("form"), r["T"], r["top_cell"], r.get("top_letters")) for r in rows]
    print(json.dumps({"gate_verdict": gv, "checks": checks, "detected": det, "recovered": rec, "summary": summary}))


if __name__ == "__main__":
    main()
