#!/usr/bin/env python3
"""P33 pilot feature runner (SOLVER role): runs every family solver on every ciphertext of a challenges.json and
writes one JSON line per challenge with each family's best candidate. Reads ciphertexts only.

  OMP_NUM_THREADS=1 python3 -I audit/p33/solver/pilot33.py CHALLENGES.json OUT.jsonl [--procs 4]
        [--lm6 R59_LM6.bin] [--rk RK_SOLVE_BINARY --lm LM6.bin] [--no-word]
  --lm6: R59's order-6 letter model (sha256 checked against r59/blind/LM_SHA256), used by O3's second stage.
"""
import argparse
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lm33 as L  # noqa: E402
import solve33 as V  # noqa: E402

WORDS = Path(__file__).resolve().parents[3] / "k4kit" / "data" / "word_model_orth.tsv"
NO_WORD = False
LM6 = None
ONLY = None


def run_one(item):
    cid, ct = item
    c = L.to_int(ct)
    out = {"id": cid, "cands": {}, "secs": {}}
    jobs = [("D1", V.solve_periodic), ("D2", V.solve_D2), ("D3", V.solve_D3), ("D4", V.solve_D4),
            ("O3", lambda x: V.solve_O3(x, lm=LM6))]
    if not NO_WORD:
        jobs.append(("D1W", V.solve_D1_word))
    if ONLY:
        jobs = [j for j in jobs if j[0] in ONLY]
    for name, fn in jobs:
        t0 = time.process_time()
        out["cands"][name] = fn(c)
        out["secs"][name] = round(time.process_time() - t0, 2)
    if not ONLY or "D1O" in ONLY:
        t0 = time.process_time()
        out["cands"]["D1O"] = V.solve_D1_omit(c)
        out["secs"]["D1O"] = round(time.process_time() - t0, 2)
    if "D4" in out["cands"] and (not ONLY or "D4O" in ONLY):
        t0 = time.process_time()
        out["cands"]["D4O"] = V.solve_D4_omit(c, out["cands"]["D4"])
        out["secs"]["D4O"] = round(time.process_time() - t0, 2)
    return out


def init(no_word, lm6_path, only=None):
    global NO_WORD, LM6, ONLY
    NO_WORD = no_word
    ONLY = set(only) if only else None
    LM6 = L.LM6(lm6_path) if lm6_path else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("challenges")
    ap.add_argument("out")
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--rk")
    ap.add_argument("--lm")
    ap.add_argument("--no-word", action="store_true")
    ap.add_argument("--lm6")
    ap.add_argument("--only", help="comma-separated subset of D1,D2,D3,D4,O3,D1W,D1O,D4O (D4O needs D4)")
    a = ap.parse_args()
    ch = json.loads(Path(a.challenges).read_text())
    items = [(x["id"], x["ciphertext"]) for x in ch["challenges"]]
    if Path(a.out).exists():
        raise SystemExit("refusing to overwrite")
    if a.lm6 and not L.lm6_sha_ok(a.lm6):
        raise SystemExit("order-6 model does not match r59/blind/LM_SHA256")
    rows = {}
    with Pool(a.procs, initializer=init, initargs=(a.no_word, a.lm6, a.only.split(",") if a.only else None)) as pool:
        for r in pool.imap_unordered(run_one, items):
            rows[r["id"]] = r
            print(f"{len(rows)}/{len(items)} {r['id']} {r['secs']}", flush=True)
    if a.rk:
        t0 = time.time()
        o1 = V.solve_O1_batch(items, a.rk, a.lm, WORDS, procs=a.procs)
        for cid, r in o1.items():
            rows[cid]["o1"] = r
        print(f"running key: {len(o1)} done in {time.time() - t0:.0f} s wall", flush=True)
    with open(a.out, "w") as f:
        for cid, _ in items:
            f.write(json.dumps(rows[cid], sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
