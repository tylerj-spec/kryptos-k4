#!/usr/bin/env python3
"""R128 target (PREREGISTRATION section 3). Runs once, only after the gate's GO and its freeze are committed and pushed.
CRIB_ASSISTED, aggregate-only: for each of L161's 26 routes, Part A runs R109's per-cell check on unroute(K4) (1,152
cells); Part B runs R117's X112 scan on K4 with the routed hypothesis (768 cells) plus 10 route-matched letter-shuffles
of K4 (seed 1280400; OPEN counts only). Usage: python3 -I r128/run_target128.py --out-dir r128/k4"""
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
sys.path[:0] = [str(HERE), str(ROOT / "r119"), str(ROOT / "r109"), str(ROOT / "r117"), str(ROOT / "r112"),
                str(ROOT / "r98")]
import routes119 as RT  # noqa: E402
import check109 as K  # noqa: E402
import run_target109 as T9  # noqa: E402
import run_target117 as T7  # noqa: E402
import slidefair98 as SF  # noqa: E402
import x112 as X  # noqa: E402
import ref112 as RF  # noqa: E402

CT_SHA = "2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3"
CLUE_SHA = "63121ceaddaa577427dec10d169975a96b6c21c9e4f344ccc7d4c4064650425b"
SHUFFLE_SEED, N_SHUF, WORKERS = 1280400, 10, 3
GATE = "r128/holdout/GATE.json"
GATE_LOG = "r128/holdout/GATE_RESOURCE_LOG.json"
GATE_FREEZE = "r128/holdout/GATE_FROZEN.sha256"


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
    verify_manifest("r128/PROTOCOL.sha256")
    source = verify_manifest("r128/SOURCE.sha256")
    gate = json.loads((ROOT / GATE).read_text())
    need(gate.get("gate_verdict") == "GO" and gate.get("status") == "COMPLETE", "gate is not a complete GO")
    need(all(gate["source_sha256"][f] == source[f"r128/{f}"] for f in gate["source_sha256"]),
         "gate covers other source")
    need(json.loads((ROOT / GATE_LOG).read_text())["status"] == "COMPLETE", "gate run was not COMPLETE")
    frozen = verify_manifest(GATE_FREEZE)
    need({GATE, GATE_LOG, "r128/PROTOCOL.sha256", "r128/SOURCE.sha256"} <= set(frozen), "incomplete gate freeze")
    for rel in (GATE, GATE_LOG, GATE_FREEZE, "r128/SOURCE.sha256", "r128/PROTOCOL.sha256", "r128/QA_MANIFEST.json"):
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


def part_a(job):
    name, xs, hyp = job
    cells, prim, exact = {}, Counter(), Counter()
    for L, s1, s2, F in T9.CELLS:
        v, p, _ = K.exact(xs, hyp, L, s1, s2, F)
        prim[p] += 1
        exact[v] += 1
        rec = {"exact": v}
        if v == "INCONSISTENT":
            rec["dfs_crosscheck"] = K.dfs_crosscheck(xs, hyp, L, s1, s2, F)
            rec["drop"] = K.drop(xs, hyp, L, s1, s2, F)
            cells[f"L{L}_s{s1:+d}{s2:+d}_F{F}"] = rec
    return name, {"exact_counts": dict(exact), "primary_counts": dict(prim), "inconsistent_cells": cells}


def open_count(ct, hyp):
    return sum(X.check(ct, hyp, conv, p) == "OPEN" for conv in SF.CONVENTIONS for p in T7.P_ALL)


def part_b(job):
    name, ct, hyp_y, shuffles = job
    counts, cells = T7.scan_input((ct, hyp_y, True))
    pairs = {f"a{a}": sum(hyp_y[i] is not None and hyp_y[i + 1] is not None for i in X.pair_starts(97, a))
             for a in (0, 1)}
    return name, {"pairs": pairs, "by_key_structure": counts,
                  "totals": {v: sum(c[v] for c in counts.values()) for v in T7.VERDICTS}, "cells": cells,
                  "null_open": [open_count(s, hyp_y) for s in shuffles]}


def main():
    import multiprocessing as mp
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, required=True)
    out = ap.parse_args().out_dir
    need(not (out / "AGGREGATES.json").exists(), "outputs already exist; no overwrite or retry")
    t0w, t0c = time.time(), time.process_time()
    head = prerequisites()
    raw = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_bytes()
    need(hashlib.sha256(raw).hexdigest() == CT_SHA, "ciphertext source hash mismatch")
    ct = raw.decode("ascii").strip()
    need(len(ct) == 97 and all(c in SF.AZ for c in ct), "invalid ciphertext")
    rng = random.Random(SHUFFLE_SEED)
    shuffles, seen = [], {ct}
    while len(shuffles) < N_SHUF:
        lst = list(ct)
        rng.shuffle(lst)
        s = "".join(lst)
        if s not in seen:
            seen.add(s)
            shuffles.append(s)
    need(all(Counter(s) == Counter(ct) for s in shuffles), "shuffle frequency mismatch")
    obs = observations()
    hyp = [obs.get(i) for i in range(97)]
    routes = RT.routes()
    jobs_a = [(r["name"], RT.unroute(ct, r["perm"]), hyp) for r in routes]
    jobs_b = [(r["name"], ct, [obs.get(r["perm"][j]) for j in range(97)], shuffles) for r in routes]
    with mp.get_context("fork").Pool(WORKERS) as pool:
        res_a = dict(pool.imap(part_a, jobs_a))
        res_b = dict(pool.imap(part_b, jobs_b))
    out.mkdir(parents=True, exist_ok=True)
    (out / "INPUTS.tsv").write_text("id\tciphertext\n" + "K4\t" + ct + "\n" +
                                    "".join(f"SHUF_{k:02d}\t{s}\n" for k, s in enumerate(shuffles)))
    res = {"round": "R128", "head_commit_at_start": head, "ciphertext_sha256": CT_SHA, "clue_source_sha256": CLUE_SHA,
           "shuffle_seed": SHUFFLE_SEED, "workers": WORKERS,
           "routes": [{"route": r["name"], "status": r["status"], "part_a": res_a[r["name"]],
                       "part_b": res_b[r["name"]]} for r in routes],
           "wall_s": round(time.time() - t0w, 2), "cpu_s_parent": round(time.process_time() - t0c, 2)}
    (out / "AGGREGATES.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({x["route"]: [x["part_a"]["exact_counts"].get("INCONSISTENT", 0), x["part_b"]["totals"],
                                   x["part_b"]["pairs"]] for x in res["routes"]}))


if __name__ == "__main__":
    main()
