#!/usr/bin/env python3
"""R121 target (PREREGISTRATION section 4). Runs once, only after the gate's GO and its freeze are committed and pushed.
K4 only: the complete check C121 (with Amendment 1's per-state cap) on all 702 order <= 2 vectors (exact), with DROP for the vectors X115 had not excluded
at DROP, and feasible-state counts for R116's 8 OPEN vectors. Writes verdicts and counts only.
Usage: python3 -I r121/run_target121.py --out-dir r121/k4"""
import argparse
import ast
import hashlib
import itertools
import json
import random
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE)]
import complete121 as C  # noqa: E402

CT_SHA = "2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3"
CLUE_SHA = "63121ceaddaa577427dec10d169975a96b6c21c9e4f344ccc7d4c4064650425b"
WORKERS = 3
GATE, GATE_LOG, GATE_FREEZE = "r121/holdout/GATE.json", "r121/holdout/GATE_RESOURCE_LOG.json", "r121/holdout/GATE_FROZEN.sha256"
R116_EVAL, R116_AGG = "r116/k4/EVALUATION.json", "r116/k4/AGGREGATES.json"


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
    verify_manifest("r121/PROTOCOL.sha256")
    source = verify_manifest("r121/SOURCE.sha256")
    gate = json.loads((ROOT / GATE).read_text())
    need(gate.get("gate_verdict") == "GO" and gate.get("status") == "COMPLETE", "gate is not a complete GO")
    need(all(gate["source_sha256"][f] == source[f"r121/{f}"] for f in gate["source_sha256"]), "gate covers other source")
    need(json.loads((ROOT / GATE_LOG).read_text())["status"] == "COMPLETE", "gate run was not COMPLETE")
    frozen = verify_manifest(GATE_FREEZE)
    need({GATE, GATE_LOG, "r121/PROTOCOL.sha256", "r121/SOURCE.sha256"} <= set(frozen), "incomplete gate freeze")
    for rel in (GATE, GATE_LOG, GATE_FREEZE, "r121/SOURCE.sha256", "r121/PROTOCOL.sha256", "r121/QA_MANIFEST.json"):
        committed(rel)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def observations():
    path = ROOT / "r73/sealed/reveal_k4.py"
    need(sha_file(path) == CLUE_SHA, "published observation source changed")
    found = [ast.literal_eval(n.value) for n in ast.parse(path.read_text()).body
             if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CLUES" for t in n.targets)]
    need(len(found) == 1, "expected one literal CLUES assignment")
    obs = {}
    for start, text in found[0]:
        for off, ch in enumerate(text):
            need(start + off not in obs, "overlapping observations")
            obs[start + off] = ch
    need(len(obs) == 24, "invalid observations")
    return obs


def k4_ciphertext():
    raw = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_bytes()
    need(hashlib.sha256(raw).hexdigest() == CT_SHA, "ciphertext source hash mismatch")
    ct = raw.decode("ascii").strip()
    need(len(ct) == 97 and all("A" <= c <= "Z" for c in ct), "invalid ciphertext")
    return ct


CT, OBS = None, None


def run_vector(job):
    key, x115_verdict, primary = job
    a = tuple(int(t) for t in key.split(","))
    feasible, nf, nu = C.decide(CT, OBS, a, count=primary)
    out = {"vector": key, "x115": x115_verdict,
           "c121": "FEASIBLE" if feasible else "UNDECIDED" if nu else "EXCL", "undecided_states": nu}
    if primary:
        out["feasible_states"] = nf
    if out["c121"] != "EXCL":
        out["c121_drop"] = "NOT_EXCLUDED"
    elif x115_verdict == "EXCL_DROP":
        out["c121_drop"] = "IMPLIED_BY_X115"
    else:
        excl_all = True
        for q in sorted(OBS):
            fq, _, nuq = C.decide(CT, OBS, a, drop=q)
            if fq or nuq:
                excl_all = False
                break
        out["c121_drop"] = "EXCL_DROP" if excl_all else "EXCL"
    return out


def main():
    import multiprocessing as mp
    global CT, OBS
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, required=True)
    out = ap.parse_args().out_dir
    need(not (out / "AGGREGATES.json").exists(), "outputs already exist; no overwrite or retry")
    t0w, t0c = time.time(), time.process_time()
    head = prerequisites()
    CT, OBS = k4_ciphertext(), observations()
    cells = json.loads((ROOT / R116_AGG).read_text())["K4_cells_L1_L2"]
    primary = set(json.loads((ROOT / R116_EVAL).read_text())["K4_OPEN_vectors"]["2"])
    need(len(cells) == 702 and len(primary) == 8, "unexpected R116 inputs")
    jobs = [(k, v, k in primary) for k, v in sorted(cells.items())]
    out.mkdir(parents=True, exist_ok=True)
    with mp.get_context("fork").Pool(WORKERS) as pool:
        rows = list(pool.imap(run_vector, jobs))
    res = {"round": "R121", "head_commit_at_start": head, "ciphertext_sha256": CT_SHA, "clue_source_sha256": CLUE_SHA,
           "workers": WORKERS, "vectors": rows, "wall_s": round(time.time() - t0w, 2),
           "cpu_s_parent": round(time.process_time() - t0c, 2)}
    (out / "AGGREGATES.json").write_text(json.dumps(res, indent=1) + "\n")
    print("vectors", len(rows), "feasible", sum(r["c121"] == "FEASIBLE" for r in rows))


if __name__ == "__main__":
    main()
