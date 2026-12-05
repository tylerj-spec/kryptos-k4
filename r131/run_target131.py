#!/usr/bin/env python3
"""R131 target (PREREGISTRATION section 6). Runs once, only after the gate's GO and its freeze are committed and
pushed. CRIB_ASSISTED, exact: a full primary scan of K4 with the 24 published letters; 20 K4 letter-shuffles (seed
1310400) as a matched null; the reference re-checks K4 on every setting of widths 2-6, on 2,000 wider settings (seed
1310500) and on every K4 pass in a decided cell. Usage: python3 -I r131/run_target131.py --out-dir r131/k4"""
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

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import amsco131 as A  # noqa: E402
import ref131 as R  # noqa: E402

CT_SHA = "2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3"
CLUE_SHA = "63121ceaddaa577427dec10d169975a96b6c21c9e4f344ccc7d4c4064650425b"
REG_HASH = "8a785302fe0edfe81d340921492c1069849af3c09b8ecc8c35ce8bd8b88e7238"
SHUFFLE_SEED, N_SHUF, REF_SEED, N_REF_WIDE, N_SMALL, DETAIL_CAP = 1310400, 20, 1310500, 2000, 6976, 1000
GATE = "r131/holdout/GATE.json"
GATE_LOG = "r131/holdout/GATE_RESOURCE_LOG.json"
GATE_FREEZE = "r131/holdout/GATE_FROZEN.sha256"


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
    verify_manifest("r131/PROTOCOL.sha256")
    source = verify_manifest("r131/SOURCE.sha256")
    gate = json.loads((ROOT / GATE).read_text())
    need(gate.get("gate_verdict") == "GO" and gate.get("status") == "COMPLETE", "gate is not a complete GO")
    need(all(gate["source_sha256"][f] == source[f"r131/{f}"] for f in gate["source_sha256"]), "gate covers other source")
    need(json.loads((ROOT / GATE_LOG).read_text())["status"] == "COMPLETE", "gate run was not COMPLETE")
    frozen = verify_manifest(GATE_FREEZE)
    need({GATE, GATE_LOG, "r131/PROTOCOL.sha256", "r131/SOURCE.sha256"} <= set(frozen), "incomplete gate freeze")
    for rel in (GATE, GATE_LOG, GATE_FREEZE, "r131/SOURCE.sha256", "r131/PROTOCOL.sha256", "r131/QA_MANIFEST.json"):
        committed(rel)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def observations():
    path = ROOT / "r73/sealed/reveal_k4.py"
    need(sha_file(path) == CLUE_SHA, "published observation source changed")
    found = [ast.literal_eval(n.value) for n in ast.parse(path.read_text()).body
             if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CLUES" for t in n.targets)]
    need(len(found) == 1, "expected one literal CLUES assignment")
    obs = {s + i: ch for s, text in found[0] for i, ch in enumerate(text)}
    need(sorted(obs) == list(R.POS), "published positions differ from the protocol positions")
    return "".join(obs[i] for i in R.POS)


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


def idx(ct):
    return np.array([A.AZ.index(c) for c in ct])


def order_period_totals(c):
    return {o: {str(p): [sum(c[o][v][str(p)][k] for v in A.VNAMES) for k in (0, 1)] for p in range(1, 27)}
            for o in A.ORDERS}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, required=True)
    out = ap.parse_args().out_dir
    need(not (out / "AGGREGATES.json").exists(), "outputs already exist; no overwrite or retry")
    t0w, t0c = time.time(), time.process_time()
    head = prerequisites()
    table = json.loads((HERE / "data" / "POWER_TABLE.json").read_text())
    decided = {o: set(table["power_periods"][o]) for o in A.ORDERS}
    raw = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_bytes()
    need(hashlib.sha256(raw).hexdigest() == CT_SHA, "ciphertext source hash mismatch")
    ct = raw.decode("ascii").strip()
    need(len(ct) == 97 and all(c in A.AZ for c in ct), "invalid ciphertext")
    crib = observations()

    P = A.placements()
    need(hashlib.sha256(np.ascontiguousarray(P).tobytes()).hexdigest() == REG_HASH, "placements changed")
    U, inv, mult = A.distinct(P)
    alive = A.check(U, idx(ct), crib)
    c = A.counts(alive, mult)
    print("K4 totals", json.dumps(order_period_totals(c)), flush=True)

    # passes in decided cells: every setting with a passing placement
    detail, pass_settings = [], set()
    for o in A.ORDERS:
        for v, var in enumerate(A.VARIANTS):
            a = alive[o][v]
            for p in sorted(decided[o]):
                rows = np.nonzero((a >> np.uint32(p)) & 1)[0]
                if len(rows):
                    sids = np.nonzero(np.isin(inv, rows))[0]
                    for sid in sids[:DETAIL_CAP]:
                        s = R.setting_by_id(int(sid))
                        key, pt = R.forced(ct, crib, s, o, var, p)
                        detail.append({"order": o, "variant": A.VNAMES[v], "p": p, "setting": A.setting(int(sid)),
                                       "forced_key": key, "forced_plaintext": pt})
                        pass_settings.add(int(sid))

    # reference re-check of K4
    rng = random.Random(REF_SEED)
    ids = list(range(N_SMALL)) + rng.sample(range(N_SMALL, len(P)), N_REF_WIDE) + sorted(pass_settings)
    dis = []
    for sid in ids:
        ref = R.passes(ct, crib, R.setting_by_id(sid))
        r = inv[sid]
        for o in A.ORDERS:
            for v, var in enumerate(A.VARIANTS):
                a = int(alive[o][v, r])
                if ref[(o, var)] != {p for p in range(1, 27) if a >> p & 1}:
                    dis.append({"setting": sid, "order": o, "variant": A.VNAMES[v]})
    print("reference re-check", len(ids), "settings;", len(dis), "disagreements", flush=True)

    shuf = shuffles(ct)
    need(all(Counter(x) == Counter(ct) for x in shuf), "shuffle frequency mismatch")
    null = []
    for n, x in enumerate(shuf):
        cx = A.counts(A.check(U, idx(x), crib), mult)
        null.append(order_period_totals(cx))
        print("null", n + 1, flush=True)

    out.mkdir(parents=True, exist_ok=True)
    res = {"round": "R131", "head_commit_at_start": head, "ciphertext_sha256": CT_SHA, "clue_source_sha256": CLUE_SHA,
           "placements_sha256": REG_HASH, "settings": int(len(P)), "distinct_placements": int(len(U)),
           "k4_counts": c, "k4_totals": order_period_totals(c), "decided_cell_passes": detail,
           "decided_cell_pass_settings": len(pass_settings),
           "reference_recheck": {"settings": len(ids), "disagreements": dis[:100], "n_disagreements": len(dis)},
           "null": {"seed": SHUFFLE_SEED, "n": N_SHUF,
                    "shuffles_sha256": hashlib.sha256("\n".join(shuf).encode()).hexdigest(), "totals": null},
           "wall_s": round(time.time() - t0w, 2), "cpu_s": round(time.process_time() - t0c, 2)}
    (out / "AGGREGATES.json").write_text(json.dumps(res, indent=1) + "\n")
    print("DONE decided-cell pass settings", len(pass_settings), "reference disagreements", len(dis), flush=True)


if __name__ == "__main__":
    main()
