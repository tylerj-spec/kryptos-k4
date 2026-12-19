#!/usr/bin/env python3
"""P35 dress rehearsal on development data (no K4 input). Puts one revealed rehearsal-1 challenge in K4's slot,
builds its shuffles with make_inputs35 (hash check pointed at the stand-in), runs the unchanged frozen P33 solver and
the stage-1 evaluator. Checks the machinery end to end; it is not a power estimate.

  python3 -I audit/p35/claude_review_20261219/dress_rehearsal.py CHALLENGE_ID N_SHUF LM6.bin OUT_DIR
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import make_inputs35 as M  # noqa: E402


def main():
    cid, n, lm, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
    ch = json.loads((ROOT / "audit/p33/acceptance/rehearsal-1/challenges.json").read_text())
    ct = next(x["ciphertext"] for x in ch["challenges"] if x["id"] == cid)
    doc = M.build(ct, expected=hashlib.sha256(ct.encode()).hexdigest(), n_shuf=n)
    doc["stand_in_for_k4"] = cid
    out.mkdir(parents=True, exist_ok=False)
    (out / "challenges.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    env = {"OMP_NUM_THREADS": "1", "PATH": "/usr/bin:/bin"}
    subprocess.run([sys.executable, "-I", str(ROOT / "audit/p33/solver/run_frozen.py"), str(out / "challenges.json"),
                    str(out), "--lm6", lm, "--procs", "2"], check=True, env=env)
    subprocess.run([sys.executable, "-I", str(HERE / "evaluate35.py"), str(out), lm, str(out / "STAGE1.json")],
                   check=True, env=env)


if __name__ == "__main__":
    main()
