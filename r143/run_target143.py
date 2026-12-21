#!/usr/bin/env python3
"""R143 target job (type B, crib-assisted, counts only). Runs only after the gate's GO and Tyler's approval of the
readiness core. K4 and 200 letter-preserving shuffles (seed 143200). Writes r143/k4/TARGET.json (feasible-setting counts
per mode, side and keyword only) and r143/k4/FROZEN.sha256. No plaintext, alphabet, key or setting is written."""
import hashlib
import json
import random
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "audit"))
import exact143 as X  # noqa: E402
from crib_gate import published_positions  # noqa: E402  pinned r42/sealed/reveal.py CLUES

K4_PATH = ROOT / "r39/ic_gate/k4_ciphertext.txt"
K4_SHA = "2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3"
N_SHUF, SHUF_SEED = 200, 143200


def job(args):
    tag, ct, crib = args
    return tag, X.counts(ct, crib)


def main():
    if json.loads((HERE / "gate/GATE.json").read_text())["verdict"] != "GO":
        raise SystemExit("gate is not GO")
    if not (HERE / "READINESS_APPROVAL.json").exists():
        raise SystemExit("no readiness approval")
    raw = K4_PATH.read_bytes()
    if hashlib.sha256(raw).hexdigest() != K4_SHA:
        raise SystemExit("K4 ciphertext hash mismatch")
    ct = raw.decode().strip()
    assert len(ct) == 97 and set(ct) <= set(X.AZ)
    crib = published_positions(ROOT)
    assert sorted(crib) == X.POS
    rng = random.Random(SHUF_SEED)
    inputs = [("K4", ct, crib)]
    for i in range(N_SHUF):
        s = list(ct)
        rng.shuffle(s)
        inputs.append((f"S{i:03d}", "".join(s), crib))
    t0 = time.time()
    with Pool(2) as pool:
        res = dict(pool.map(job, inputs))
    out = {"schema": "r143-target-v1", "k4_sha256": K4_SHA, "shuffle_seed": SHUF_SEED, "n_shuffles": N_SHUF,
           "source_sha256": {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in ("drk.c", "exact143.py", "run_target143.py")},
           "counts": res, "wall_seconds": round(time.time() - t0, 1)}
    (HERE / "k4").mkdir(exist_ok=True)
    tp = HERE / "k4/TARGET.json"
    tp.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    (HERE / "k4/FROZEN.sha256").write_text(f"{hashlib.sha256(tp.read_bytes()).hexdigest()}  r143/k4/TARGET.json\n")
    print(json.dumps({"wall": out["wall_seconds"], "n": len(res)}))


if __name__ == "__main__":
    main()
