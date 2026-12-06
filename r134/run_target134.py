#!/usr/bin/env python3
"""R134 target (PREREGISTRATION section 6). Runs once, only after the gate's GO and its freeze are committed and
pushed. CRIB_ASSISTED, exact: a full primary scan of K4 with the 24 published letters (24 conventions, both
directions); 20 K4 letter-shuffles (seed 1340400) as a matched null; a full reference scan of K4 and 2,000 sampled
window counts (seed 1340500). No decryption is produced. R132's target, unchanged except
for round-specific constants; R132's scanners are imported unchanged.
Usage: python3 -I r134/run_target134.py --raw RAW_DIR --out-dir r134/k4"""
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
sys.path.insert(1, str(ROOT / "r132"))   # R132's scanners, unchanged
import corpus134 as C  # noqa: E402
import ref132 as R  # noqa: E402
import rk132 as P  # noqa: E402

CT_SHA = "2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3"
CLUE_SHA = "63121ceaddaa577427dec10d169975a96b6c21c9e4f344ccc7d4c4064650425b"
CORPUS_SHA = "05c216380145561753ebfcd4d0ac82facf8f6efa3e4fc000d3aba4ca1c4233d7"
SHUFFLE_SEED, N_SHUF, REF_SEED, N_SAMPLE_COMBOS, PER_COMBO = 1340400, 20, 1340500, 4, 500
GATE = "r134/holdout/GATE.json"
GATE_LOG = "r134/holdout/GATE_RESOURCE_LOG.json"
GATE_FREEZE = "r134/holdout/GATE_FROZEN.sha256"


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
    verify_manifest("r134/PROTOCOL.sha256")
    source = verify_manifest("r134/SOURCE.sha256")
    gate = json.loads((ROOT / GATE).read_text())
    need(gate.get("gate_verdict") == "GO" and gate.get("status") == "COMPLETE", "gate is not a complete GO")
    need(all(gate["source_sha256"][f] == source[f] for f in gate["source_sha256"]), "gate covers other source")
    need(json.loads((ROOT / GATE_LOG).read_text())["status"] == "COMPLETE", "gate run was not COMPLETE")
    frozen = verify_manifest(GATE_FREEZE)
    need({GATE, GATE_LOG, "r134/PROTOCOL.sha256", "r134/SOURCE.sha256"} <= set(frozen), "incomplete gate freeze")
    for rel in (GATE, GATE_LOG, GATE_FREEZE, "r134/SOURCE.sha256", "r134/PROTOCOL.sha256", "r134/QA_MANIFEST.json"):
        committed(rel)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def observations():
    path = ROOT / "r73/sealed/reveal_k4.py"
    need(sha_file(path) == CLUE_SHA, "published observation source changed")
    found = [ast.literal_eval(n.value) for n in ast.parse(path.read_text()).body
             if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CLUES" for t in n.targets)]
    need(len(found) == 1, "expected one literal CLUES assignment")
    obs = {s + i: ch for s, text in found[0] for i, ch in enumerate(text)}
    need(sorted(obs) == list(P.POS), "published positions differ from the protocol positions")
    return "".join(obs[i] for i in P.POS)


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


def summary(r):
    return {"patterns": r["patterns"], "hist": r["hist"], "max_window": r["max_window"],
            "windows": r["windows"], "run_hits": r["run_hits"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    a = ap.parse_args()
    out = a.out_dir
    need(not (out / "AGGREGATES.json").exists(), "outputs already exist; no overwrite or retry")
    t0w, t0c = time.time(), time.process_time()
    head = prerequisites()
    raw = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_bytes()
    need(hashlib.sha256(raw).hexdigest() == CT_SHA, "ciphertext source hash mismatch")
    ct = raw.decode("ascii").strip()
    need(len(ct) == 97 and all(c in P.AZ for c in ct), "invalid ciphertext")
    crib = observations()

    docs = C.documents(a.raw)
    man = C.manifest(docs)
    need(man["corpus_sha256"] == CORPUS_SHA, "corpus differs from the registered manifest")
    cp = P.Corpus(docs)
    tc = R.TextCorpus(docs)
    print("corpus", man["documents"], "documents", man["letters"], "letters", flush=True)

    t = time.time()
    k4 = P.scan(cp, ct, crib)
    k4_s = round(time.time() - t, 1)
    print("K4 primary scan", k4_s, "s; patterns", k4["patterns"], "; windows", len(k4["windows"]),
          "; run hits", len(k4["run_hits"]), flush=True)

    # reference re-check: full lists and sampled window counts
    ref = R.scan(tc, ct, crib)
    dis = [k for k in ("windows", "run_hits", "groups") if k4[k] != ref[k]]
    rng = random.Random(REF_SEED)
    combos = rng.sample([(d, pat) for d in P.DIRS for pat in k4["groups"]], N_SAMPLE_COMBOS)
    v97 = cp.valid(P.N)
    sampled, bad = 0, []
    for d, pat in combos:
        codes = np.frombuffer(pat.encode("ascii"), dtype=np.uint8) - 65
        _, _, w = P.window_counts(cp, d, codes)
        n = 0
        while n < PER_COMBO:
            g = rng.randrange(len(v97))
            if not v97[g]:
                continue
            doc, off = cp.locate(g)
            rc = R.window_count(tc, d, doc, off, pat)
            sampled += 1
            n += 1
            if int(w[g]) != rc:
                bad.append({"dir": d, "doc": cp.ids[doc], "offset": off, "primary": int(w[g]), "reference": rc})
    print("reference re-check: list disagreements", dis, "; sampled", sampled, "; count disagreements", len(bad),
          flush=True)

    shuf = shuffles(ct)
    need(all(Counter(x) == Counter(ct) for x in shuf), "shuffle frequency mismatch")
    null = []
    for n, x in enumerate(shuf):
        r = P.scan(cp, x, crib)
        null.append({"patterns": r["patterns"], "hist": r["hist"], "max_window": r["max_window"],
                     "n_windows": len(r["windows"]), "n_run_hits": len(r["run_hits"]),
                     "windows": r["windows"], "run_hits": r["run_hits"]})
        print("null", n + 1, "max_window", r["max_window"], "run hits", len(r["run_hits"]), flush=True)

    out.mkdir(parents=True, exist_ok=True)
    res = {"round": "R134", "head_commit_at_start": head, "ciphertext_sha256": CT_SHA, "clue_source_sha256": CLUE_SHA,
           "corpus_sha256": CORPUS_SHA, "documents": man["documents"], "letters": man["letters"],
           "k4": summary(k4), "k4_patterns": k4["groups"], "k4_scan_s": k4_s,
           "reference_recheck": {"list_disagreements": dis, "sampled_window_counts": sampled,
                                 "count_disagreements": bad[:100], "n_count_disagreements": len(bad),
                                 "reference_windows": len(ref["windows"]), "reference_run_hits": len(ref["run_hits"])},
           "null": {"seed": SHUFFLE_SEED, "n": N_SHUF,
                    "shuffles_sha256": hashlib.sha256("\n".join(shuf).encode()).hexdigest(), "scans": null},
           "wall_s": round(time.time() - t0w, 2), "cpu_s": round(time.process_time() - t0c, 2)}
    (out / "AGGREGATES.json").write_text(json.dumps(res, indent=1) + "\n")
    print("DONE K4 windows", len(k4["windows"]), "run hits", len(k4["run_hits"]), "reference disagreements",
          len(dis) + len(bad), flush=True)


if __name__ == "__main__":
    main()
