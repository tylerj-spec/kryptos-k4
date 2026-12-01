#!/usr/bin/env python3
"""R129 nulls (PREREGISTRATION section 4). One chunk of 50 of the 300 new letter-shuffles of K4 (seed 1290400; skipping
K4 itself and R127's 30 shuffles), each through S123's full 20-cell search (seeds A 1290402 * 1000 + k,
B 1290403 * 1000 + k, k = 1..300), 4 workers. Runs only after the gate's GO and its freeze are committed. BLIND: reads
the K4 ciphertext only to shuffle it; no published letter. Usage: python3 -I r129/run_nulls129.py --chunk C"""
import argparse
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "r124")]
import common129 as K  # noqa: E402
import s123 as X  # noqa: E402

SHUFFLE_SEED, SEED_A, SEED_B, WORKERS, N_NULL = 1290400, 1290402, 1290403, 4, 300


def prerequisites():
    qa = json.loads((HERE / "QA_MANIFEST.json").read_text())
    K.need(qa.get("gate_verdict") == "GO" and qa.get("mode") == "blind", "QA manifest does not say GO / blind")
    K.need(qa.get("preregistration_sha256") == K.sha_file(HERE / "PREREGISTRATION.md"), "preregistration hash mismatch")
    K.verify_manifest("r129/PROTOCOL.sha256")
    source = K.verify_manifest("r129/SOURCE.sha256")
    gate = json.loads((HERE / "holdout/GATE.json").read_text())
    K.need(gate.get("gate_verdict") == "GO" and gate.get("status") == "COMPLETE", "gate is not a complete GO")
    K.need(all(gate["source_sha256"][f] == source[f"r129/{f}"] for f in gate["source_sha256"]),
           "gate covers other source")
    frozen = K.verify_manifest("r129/holdout/GATE_FROZEN.sha256")
    K.need({"r129/holdout/GATE.json", "r129/PROTOCOL.sha256", "r129/SOURCE.sha256"} <= set(frozen),
           "incomplete gate freeze")
    for rel in ("r129/holdout/GATE.json", "r129/holdout/GATE_FROZEN.sha256", "r129/SOURCE.sha256",
                "r129/PROTOCOL.sha256", "r129/QA_MANIFEST.json"):
        K.committed(rel)
    return K.head()


def shuffles(ct):
    rng = random.Random(SHUFFLE_SEED)
    seen = {ct, *K.r127_shuffles().values()}
    out = []
    while len(out) < N_NULL:
        lst = list(ct)
        rng.shuffle(lst)
        s = "".join(lst)
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


def run(job):
    k, ct = job
    o = X.full_search(ct, SEED_A * 1000 + k, SEED_B * 1000 + k)
    cells = [{"B": c["B"], "L": c["L"], "sigma": c["sigma"], "pick": c["pick"], "score": c["score"],
              "plaintext": None if c["pick"] is None else c["srch" + c["pick"]]["plaintext"]} for c in o["cells"]]
    return {"k": k, "ct": ct, "T": o["T"], "top_cell": o["top_cell"], "cells": cells,
            "witness_failures": o["witness_failures"]}


def main():
    import multiprocessing as mp
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunk", type=int, required=True)
    c = ap.parse_args().chunk
    K.need(0 <= c < K.N_CHUNKS, "chunk out of range")
    out = HERE / f"nulls/CHUNK_{c}.json"
    K.need(not out.exists(), "chunk output exists; no overwrite or retry")
    t0 = time.time()
    head = prerequisites()
    raw = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_bytes()
    K.need(K.sha_file(ROOT / "r39/ic_gate/k4_ciphertext.txt") == K.CT_SHA, "ciphertext source hash mismatch")
    ct = raw.decode("ascii").strip()
    K.need(len(ct) == 97 and all(ch in X.AZ for ch in ct), "invalid ciphertext")
    nulls = shuffles(ct)
    jobs = [(k, nulls[k - 1]) for k in range(c * K.CHUNK + 1, (c + 1) * K.CHUNK + 1)]
    X.load()
    with mp.get_context("fork").Pool(WORKERS) as pool:
        rows = list(pool.imap(run, jobs))
    out.parent.mkdir(exist_ok=True)
    rep = {"round": "R129", "chunk": c, "head_at_run": head,
           "seeds": {"shuffle": SHUFFLE_SEED, "A": SEED_A, "B": SEED_B}, "items": rows,
           "wall_s": round(time.time() - t0, 2)}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"chunk": c, "items": len(rows), "witness_failures": sum(r["witness_failures"] for r in rows),
                      "wall_s": rep["wall_s"]}))


if __name__ == "__main__":
    main()
