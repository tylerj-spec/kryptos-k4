#!/usr/bin/env python3
"""R126 target (PREREGISTRATION section 4). Runs once, only after the gate's GO and its freeze are committed and pushed.
BLIND: reads only the K4 ciphertext (hash-checked); no published plaintext letter or position. K4 is item 0; items 1-30
are letter-shuffles of K4 (seed 1260400). Every item gets S123's full 20-cell search (seeds A 1260402 * 1000 + k,
B 1260403 * 1000 + k); every cell's outputs are written for every item, the nulls included.
Usage: python3 -I r126/run_target126.py --out-dir r126/k4"""
import argparse
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "r124")]
import common126 as K  # noqa: E402
import s123 as X  # noqa: E402

SHUFFLE_SEED, SEED_A, SEED_B, N_NULL, WORKERS = 1260400, 1260402, 1260403, 30, 3
GATE = "r126/holdout/GATE.json"
GATE_LOG = "r126/holdout/GATE_RESOURCE_LOG.json"
GATE_FREEZE = "r126/holdout/GATE_FROZEN.sha256"


def prerequisites():
    qa = json.loads((HERE / "QA_MANIFEST.json").read_text())
    K.need(qa.get("gate_verdict") == "GO" and qa.get("mode") == "blind", "QA manifest does not say GO / blind")
    K.need(qa.get("preregistration_sha256") == K.sha_file(HERE / "PREREGISTRATION.md"), "preregistration hash mismatch")
    K.verify_manifest("r126/PROTOCOL.sha256")
    source = K.verify_manifest("r126/SOURCE.sha256")
    gate = json.loads((ROOT / GATE).read_text())
    K.need(gate.get("gate_verdict") == "GO" and gate.get("status") == "COMPLETE", "gate is not a complete GO")
    K.need(all(gate["source_sha256"][f] == source[f"r126/{f}"] for f in gate["source_sha256"]),
           "gate covers other source")
    log = json.loads((ROOT / GATE_LOG).read_text())
    K.need(log["status"] == "COMPLETE", "gate run was not COMPLETE")
    frozen = K.verify_manifest(GATE_FREEZE)
    K.need({GATE, GATE_LOG, "r126/PROTOCOL.sha256", "r126/SOURCE.sha256"} <= set(frozen), "incomplete gate freeze")
    for rel in (GATE, GATE_LOG, GATE_FREEZE, "r126/SOURCE.sha256", "r126/PROTOCOL.sha256", "r126/QA_MANIFEST.json"):
        K.committed(rel)
    return K.head()


def run(job):
    k, ct = job
    return {"item": k, "ct": ct, **X.full_search(ct, SEED_A * 1000 + k, SEED_B * 1000 + k)}


def main():
    import multiprocessing as mp
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, required=True)
    out = ap.parse_args().out_dir
    K.need(not (out / "CANDIDATES.json").exists(), "outputs already exist; no overwrite or retry")
    t0 = time.time()
    head = prerequisites()
    raw = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_bytes()
    K.need(K.sha_file(ROOT / "r39/ic_gate/k4_ciphertext.txt") == K.CT_SHA, "ciphertext source hash mismatch")
    ct = raw.decode("ascii").strip()
    K.need(len(ct) == 97 and all(ch in X.AZ for ch in ct), "invalid ciphertext")
    rng = random.Random(SHUFFLE_SEED)
    inputs = [ct]
    for _ in range(N_NULL):
        lst = list(ct)
        rng.shuffle(lst)
        inputs.append("".join(lst))
    X.load()
    with mp.get_context("fork").Pool(WORKERS) as pool:
        rows = list(pool.imap(run, list(enumerate(inputs))))
    out.mkdir(parents=True, exist_ok=True)
    lines = [f"{k}\t{'K4' if k == 0 else 'shuffle'}\t{s}\n" for k, s in enumerate(inputs)]
    (out / "INPUTS.tsv").write_text("".join(lines))
    rep = {"round": "R126", "head_at_run": head, "seeds": {"shuffle": SHUFFLE_SEED, "A": SEED_A, "B": SEED_B},
           "items": rows, "wall_s": round(time.time() - t0, 2)}
    (out / "CANDIDATES.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"items": len(rows), "T_K4": rows[0]["T"], "top_cell_K4": rows[0]["top_cell"],
                      "witness_failures": sum(r["witness_failures"] for r in rows), "wall_s": rep["wall_s"]}))


if __name__ == "__main__":
    main()
