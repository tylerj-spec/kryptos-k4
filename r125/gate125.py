#!/usr/bin/env python3
"""R125 sealed gate (PREREGISTRATION section 3; before any K4 input; reads no K4 file and no published letter).
Two fresh development plants (seed 1250901: U from Tom Sawyer at CELLS[3], G from the Carter first half at CELLS[16];
no 20-letter run shared with R120/R123/R124 plants) and two nulls (one uniform random, one shuffle of plant 0), each
through S123's full 20-cell search (seeds A 1250902 * 1000 + k, B 1250903 * 1000 + k).
Usage: python3 -I r125/gate125.py OUT.json"""
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "r124")]
import common125 as K  # noqa: E402
import s123 as X  # noqa: E402

SEED_PLANTS, SEED_A, SEED_B, WORKERS = 1250901, 1250902, 1250903, 3


def items():
    ts, cf = X.D.dev_tokens()
    grams = X.used_grams()
    cal = json.loads((ROOT / "r124/calib/CALIBRATION.json").read_text())
    for r in cal["rows"]:
        if r["kind"] == "plant":
            grams.update(r["pt"][i:i + X.NGRAM] for i in range(len(r["pt"]) - X.NGRAM + 1))
    rng = random.Random(SEED_PLANTS)
    out = []
    for kind, toks, src, ci in (("U", ts, "tom_sawyer", 3), ("G", cf, "carter_first_half", 16)):
        b, L, sig = X.C.CELLS[ci]
        forms = X.window(rng, toks, ("U", "G"), reject=lambda f: X.shares(f, grams))
        s1, s2, A, c, primer = X.cipher_params(rng, sig, L)
        pt = forms[kind]
        out.append({"kind": "plant", "form": kind, "source": src, "B": b, "L": L, "sigma": sig, "pt": pt,
                    "ct": X.encrypt(pt, b, L, s1, s2, A, c, primer)})
    out.append({"kind": "random", "ct": "".join(rng.choice(X.AZ) for _ in range(97))})
    lst = list(out[0]["ct"])
    rng.shuffle(lst)
    out.append({"kind": "shuffle", "of": 0, "ct": "".join(lst)})
    return out


def run(job):
    k, it = job
    o = X.full_search(it["ct"], SEED_A * 1000 + k, SEED_B * 1000 + k, pt=it.get("pt"))
    row = {"item": k, **it, **o}
    if it["kind"] == "plant":
        row["right_cell"] = o["top_cell"] == [it["B"], it["L"], it["sigma"]]
    return row


def main():
    import multiprocessing as mp
    out = Path(sys.argv[1])
    K.need(not out.exists(), "output exists; no overwrite or retry")
    K.verify_manifest("r125/PROTOCOL.sha256")
    src = K.verify_manifest("r125/SOURCE.sha256")
    th = K.theta()
    X.load()
    t0 = time.time()
    with mp.get_context("fork").Pool(WORKERS) as pool:
        rows = list(pool.imap(run, list(enumerate(items()))))
    plants = [r for r in rows if r["kind"] == "plant"]
    nulls = [r for r in rows if r["kind"] != "plant"]
    checks = {"plants_top_true_cell_ge90_above_theta": all(r["right_cell"] and r.get("top_letters", 0) >= 90
                                                             and r["T"] >= th for r in plants),
              "nulls_below_theta": all(r["T"] < th for r in nulls),
              "picked_outputs_witnessed": all(c["pick"] is None or c["srch" + c["pick"]]["witness_ok"]
                                              for r in rows for c in r["cells"])}
    rep = {"round": "R125", "status": "COMPLETE", "theta": th, "checks": checks,
           "gate_verdict": "GO" if all(checks.values()) else "NO-GO",
           "witness_failures_any_search": sum(r["witness_failures"] for r in rows),
           "source_sha256": {k.split("/")[-1]: v for k, v in src.items()}, "rows": rows,
           "wall_s": round(time.time() - t0, 2)}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"gate_verdict": rep["gate_verdict"], "checks": checks,
                      "summary": [(r["kind"], r["T"], r["top_cell"], r.get("top_letters")) for r in rows]}))


if __name__ == "__main__":
    main()
