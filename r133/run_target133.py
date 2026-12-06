#!/usr/bin/env python3
"""R133 target (PREREGISTRATION section 6): K4 + K5 and 100 K5-permutation nulls through R59's frozen solver.

Runs ONLY once K5 is released and authenticated: it refuses unless the gate is a frozen GO and the additive provenance
addendum r133/k5/K5_PROVENANCE.md and r133/k5/k5_ciphertext.txt are committed. No published letter, position or mask
is read here.

Usage: python3 -I r133/run_target133.py --lm LM.bin --solver RK_SOLVE --work WORKDIR --out-dir r133/k4
Writes WORKDIR/RESULTS.jsonl (solver texts; pushed only on NO DEPTH SIGNAL) and OUT_DIR/AGGREGATES.json (scores only)."""
import argparse
import hashlib
import json
import random
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import depth133 as D  # noqa: E402
import run133  # noqa: E402

CT_SHA = "2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3"
NULL_SEED, N_NULLS = 1330070, 100
QA, GATE, GATE_FREEZE = "r133/QA_MANIFEST.json", "r133/holdout/GATE.json", "r133/holdout/GATE_FROZEN.sha256"
K5_PROV, K5_CT = "r133/k5/K5_PROVENANCE.md", "r133/k5/k5_ciphertext.txt"


def need(cond, msg):
    if not cond:
        raise SystemExit("REFUSED: " + msg)


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def committed(rel):
    r = subprocess.run(["git", "ls-files", "--error-unmatch", rel], cwd=ROOT, capture_output=True)
    need(r.returncode == 0, f"{rel} is not committed")
    d = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", rel], cwd=ROOT)
    need(d.returncode == 0, f"{rel} differs from the committed version")


def verify_manifest(rel):
    files = []
    for line in (ROOT / rel).read_text().splitlines():
        if line.strip():
            digest, path = line.split(None, 1)
            need(sha_file(ROOT / path.strip()) == digest, f"{rel}: {path} does not verify")
            files.append(path.strip())
    return files


def load_k5():
    """K5 from the committed file; the provenance addendum must state its sha256 on a line 'K5 sha256: <hex>'."""
    for rel in (K5_PROV, K5_CT):
        need((ROOT / rel).exists(), f"{rel} is missing: K5 has not been registered (charter K5 rule)")
        committed(rel)
    m = re.findall(r"^K5 sha256:\s*([0-9a-f]{64})\s*$", (ROOT / K5_PROV).read_text(), re.M)
    need(len(m) == 1, "the provenance addendum must state exactly one 'K5 sha256:' line")
    need(sha_file(ROOT / K5_CT) == m[0], "k5_ciphertext.txt does not match the provenance addendum")
    k5 = (ROOT / K5_CT).read_text().strip()
    need(len(k5) == 97 and all(c in D.AZ for c in k5), "K5 must be exactly 97 letters A-Z (else re-register)")
    return k5


def prerequisites():
    qa = json.loads((ROOT / QA).read_text())
    need(qa.get("gate_verdict") == "GO", "QA manifest gate_verdict is not GO")
    gate = json.loads((ROOT / GATE).read_text())
    need(gate.get("gate_verdict") == "GO" and gate.get("status") == "COMPLETE", "gate is not a complete GO")
    need(all(gate["source_sha256"][f] == sha_file(HERE / f) for f in gate["source_sha256"]), "source changed since gate")
    frozen = verify_manifest(GATE_FREEZE)
    need(GATE in frozen, "gate not frozen")
    for rel in (GATE, GATE_FREEZE, QA, "r133/SOURCE.sha256", "r133/PROTOCOL.sha256"):
        committed(rel)


def target_items(c4, c5):
    """T000 = (K4, K5); N001-N100 = K4 with distinct random permutations of K5's letters (never K5 itself)."""
    rng = random.Random(NULL_SEED)
    items, seen = [{"id": "T000", "kind": "target", "c4": c4, "c5": c5}], {c5}
    while len(items) <= N_NULLS:
        lst = list(c5)
        rng.shuffle(lst)
        s = "".join(lst)
        if s not in seen:
            seen.add(s)
            items.append({"id": f"N{len(items):03d}", "kind": "null", "c4": c4, "c5": s})
    return items


def rows_for(items):
    return [(f"{it['id']}__{lab}", letters, x) for it in items for lab, _, x, letters, _ in D.depth_inputs(it["c4"], it["c5"])]


def aggregate(items, res):
    out = []
    for it in items:
        tot = {lab: res[f"{it['id']}__{lab}"]["best"]["total"] for lab, *_ in D.depth_inputs(it["c4"], it["c5"])}
        top = max(tot, key=lambda lab: (tot[lab], lab))
        out.append({"id": it["id"], "kind": it["kind"], "c5": it["c5"], "totals": {k: round(v, 4) for k, v in tot.items()},
                    "best_total": round(tot[top], 4), "top_label": top})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lm", type=Path, required=True)
    ap.add_argument("--solver", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    a = ap.parse_args()
    need(not (a.out_dir / "AGGREGATES.json").exists(), "outputs already exist; no overwrite or retry")
    t0 = time.time()
    prerequisites()
    k5 = load_k5()
    raw = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_bytes()
    need(hashlib.sha256(raw).hexdigest() == CT_SHA, "K4 ciphertext source hash mismatch")
    k4 = raw.decode("ascii").strip()
    need(len(k4) == 97 and all(c in D.AZ for c in k4), "invalid K4 ciphertext")
    run133.check_lm(a.lm)
    items = target_items(k4, k5)
    rows = rows_for(items)
    res = run133.run_rows(rows, a.work / "solver_runs", a.solver, a.lm)
    results = "".join(json.dumps(res[r[0]], sort_keys=True) + "\n" for r in rows)
    (a.work / "RESULTS.jsonl").write_text(results)
    agg = {"round": "R133", "status": "COMPLETE", "null_seed": NULL_SEED, "n_nulls": N_NULLS,
           "k4_sha256": CT_SHA, "k5_sha256": sha_file(ROOT / K5_CT),
           "results_sha256": hashlib.sha256(results.encode()).hexdigest(),
           "solver_binary_sha256": run133.sha(a.solver), "solver_params": run133.PARAMS,
           "items": aggregate(items, res)}
    a.out_dir.mkdir(parents=True, exist_ok=True)
    (a.out_dir / "AGGREGATES.json").write_text(json.dumps(agg, indent=1, sort_keys=True) + "\n")
    print("R133 target COMPLETE", len(rows), "runs", round(time.time() - t0, 1), "s; scores only in AGGREGATES.json")


if __name__ == "__main__":
    main()
