#!/usr/bin/env python3
"""R130 target (PREREGISTRATION section 4). Runs once, only after the gate's GO and its freeze are committed and
pushed. CRIB_ASSISTED, exact: arm A (s = 0) and arm B (s = 1..24) on K4 with the 24 published letters, exact and DROP,
by the primary and the reference (must agree); then 10,000 K4 letter-shuffles (seed 1300400) as a matched null, primary
only, with the reference re-checking the first 100. Usage: python3 -I r130/run_target130.py --out-dir r130/k4"""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse  # noqa: E402
import ast  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import m94_130 as M  # noqa: E402
import ref130 as R  # noqa: E402

CT_SHA = "2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3"
CLUE_SHA = "63121ceaddaa577427dec10d169975a96b6c21c9e4f344ccc7d4c4064650425b"
DISK_SHA = "97270a0c022dbbb34ef282e846f0a9dc4a264a2cc2f76f563d3287b53d7541f5"
SHUFFLE_SEED, N_SHUF, N_REF = 1300400, 10000, 100
SHIFTS = list(range(25))
GATE = "r130/holdout/GATE.json"
GATE_LOG = "r130/holdout/GATE_RESOURCE_LOG.json"
GATE_FREEZE = "r130/holdout/GATE_FROZEN.sha256"


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def need(cond, msg):
    if not cond:
        raise SystemExit("REFUSED: " + msg)


def verify_manifest(rel):
    entries = {}
    for line in (ROOT / rel).read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        need(sha_file(ROOT / name) == digest, f"{rel}: hash mismatch for {name}")
        entries[name] = digest
    return entries


def committed(rel):
    out = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=ROOT, capture_output=True)
    need(out.returncode == 0 and out.stdout == (ROOT / rel).read_bytes(), f"{rel} is not committed as on disk")


def prerequisites():
    qa = json.loads((HERE / "QA_MANIFEST.json").read_text())
    need(qa.get("gate_verdict") == "GO" and qa.get("mode") == "crib_assisted", "QA manifest does not say GO")
    need(qa.get("preregistration_sha256") == sha_file(HERE / "PREREGISTRATION.md"), "preregistration hash mismatch")
    verify_manifest("r130/PROTOCOL.sha256")
    source = verify_manifest("r130/SOURCE.sha256")
    gate = json.loads((ROOT / GATE).read_text())
    need(gate.get("gate_verdict") == "GO" and gate.get("status") == "COMPLETE", "gate is not a complete GO")
    need(all(gate["source_sha256"][f] == source[f"r130/{f}"] for f in gate["source_sha256"]),
         "gate covers other source")
    need(json.loads((ROOT / GATE_LOG).read_text())["status"] == "COMPLETE", "gate run was not COMPLETE")
    frozen = verify_manifest(GATE_FREEZE)
    need({GATE, GATE_LOG, "r130/PROTOCOL.sha256", "r130/SOURCE.sha256"} <= set(frozen), "incomplete gate freeze")
    for rel in (GATE, GATE_LOG, GATE_FREEZE, "r130/SOURCE.sha256", "r130/PROTOCOL.sha256", "r130/QA_MANIFEST.json"):
        committed(rel)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def observations():
    path = ROOT / "r73/sealed/reveal_k4.py"
    need(sha_file(path) == CLUE_SHA, "published observation source changed")
    found = [ast.literal_eval(n.value) for n in ast.parse(path.read_text()).body
             if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CLUES" for t in n.targets)]
    need(len(found) == 1, "expected one literal CLUES assignment")
    obs = {s + i: ch for s, text in found[0] for i, ch in enumerate(text)}
    need(len(obs) == 24, "expected 24 published letters")
    return obs


def canon_primary(ex, dr):
    return (sorted(tuple(sorted(e["g"].items())) for e in ex),
            sorted((d["drop"], tuple((a, -1 if b is None else b) for a, b in sorted(d["g"].items()))) for d in dr))


def canon_ref(ex, dr):
    return (sorted(ex), sorted((j, tuple((a, -1 if b is None else b) for a, b in v)) for j, v in dr))


def shuffles(ct):
    rng = random.Random(SHUFFLE_SEED)
    out, seen = [], {ct}
    while len(out) < N_SHUF:
        lst = list(ct)
        rng.shuffle(lst)
        s = "".join(lst)
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


def cells(ct, obs, disks, with_ref):
    """Per shift: canonical exact and DROP sets (primary), agreement with the reference, and the primary's records."""
    res = {}
    for s in SHIFTS:
        P = M.Problem(ct, obs, disks, 25, s)
        ex, dr = P.survivors()
        rec = {"exact": len(ex), "drop": len(dr), "canon": canon_primary(ex, dr), "P": P, "raw": (ex, dr)}
        if with_ref:
            rec["agree"] = rec["canon"] == canon_ref(*R.survivors(ct, obs, disks, 25, s))
        res[s] = rec
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, required=True)
    out = ap.parse_args().out_dir
    need(not (out / "AGGREGATES.json").exists(), "outputs already exist; no overwrite or retry")
    t0w, t0c = time.time(), time.process_time()
    head = prerequisites()
    disks = M.load_disks()
    need(M.disk_sha() == DISK_SHA, "disk file changed")
    raw = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_bytes()
    need(hashlib.sha256(raw).hexdigest() == CT_SHA, "ciphertext source hash mismatch")
    ct = raw.decode("ascii").strip()
    need(len(ct) == 97 and all(c in M.AZ for c in ct), "invalid ciphertext")
    obs = observations()

    k4 = cells(ct, obs, disks, with_ref=True)
    k4_out = []
    for s in SHIFTS:
        r = k4[s]
        P, (ex, dr) = r["P"], r["raw"]
        k4_out.append({"arm": "A" if s == 0 else "B", "s": s, "lines": P.lines, "constrained_slots": len(P.slots),
                       "exact_survivors": r["exact"], "drop_survivors": r["drop"], "implementations_agree": r["agree"],
                       "survivors": [dict(P.describe(e, ct, disks), kind="exact") for e in ex] +
                                    [dict(P.describe(d, ct, disks), kind="drop",
                                          drop_position=d["drop_position"]) for d in dr]})
    print("K4", [(c["s"], c["exact_survivors"], c["drop_survivors"], c["implementations_agree"]) for c in k4_out],
          flush=True)

    shuf = shuffles(ct)
    need(all(Counter(x) == Counter(ct) for x in shuf), "shuffle frequency mismatch")
    shuf_sha = hashlib.sha256("\n".join(shuf).encode()).hexdigest()
    nonzero, ref_agree, ref_checked = [], 0, 0
    tally = {"A": {"with_exact": 0, "with_drop": 0}, "B": {"with_exact_any_shift": 0, "with_drop_any_shift": 0}}
    for n, x in enumerate(shuf):
        r = cells(x, obs, disks, with_ref=n < N_REF)
        if n < N_REF:
            ref_checked += 1
            ref_agree += all(r[s]["agree"] for s in SHIFTS)
        tally["A"]["with_exact"] += r[0]["exact"] > 0
        tally["A"]["with_drop"] += r[0]["drop"] > 0
        tally["B"]["with_exact_any_shift"] += any(r[s]["exact"] for s in SHIFTS[1:])
        tally["B"]["with_drop_any_shift"] += any(r[s]["drop"] for s in SHIFTS[1:])
        hits = {s: [r[s]["exact"], r[s]["drop"]] for s in SHIFTS if r[s]["exact"] or r[s]["drop"]}
        if hits:
            nonzero.append({"index": n, "cells": {str(s): v for s, v in hits.items()}})
        if (n + 1) % 1000 == 0:
            print("null", n + 1, tally, flush=True)

    out.mkdir(parents=True, exist_ok=True)
    res = {"round": "R130", "head_commit_at_start": head, "ciphertext_sha256": CT_SHA, "clue_source_sha256": CLUE_SHA,
           "disk_sha256": DISK_SHA, "k4_cells": k4_out,
           "null": {"seed": SHUFFLE_SEED, "n": N_SHUF, "shuffles_sha256": shuf_sha, "tally": tally,
                    "inputs_with_any_survivor": nonzero,
                    "reference_crosscheck": {"shuffles": ref_checked, "all_cells_agree": ref_agree}},
           "wall_s": round(time.time() - t0w, 2), "cpu_s": round(time.process_time() - t0c, 2)}
    (out / "AGGREGATES.json").write_text(json.dumps(res, indent=1) + "\n")
    print("DONE", json.dumps(tally), "ref", ref_agree, "/", ref_checked, flush=True)


if __name__ == "__main__":
    main()
