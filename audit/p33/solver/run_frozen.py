#!/usr/bin/env python3
"""P33 frozen solver (SOLVER role): ciphertexts in, answers out, nothing else read.

Refuses to run unless every file in audit/p33/PROTOCOL.sha256 matches (so the solver, its calibration and the
frozen settings are exactly the registered ones) and R59's order-6 model matches r59/blind/LM_SHA256.
Then it runs the feature solvers (pilot33.py) on challenges.json, applies the frozen classifier calibration
(audit/p33/solver/CAL.json), and writes OUT_DIR/answers.json (with the protocol hash the reveal checker requires)
and OUT_DIR/solver_log.txt (label counts and CPU per challenge). It never opens a truth file.

  OMP_NUM_THREADS=1 python3 -I audit/p33/solver/run_frozen.py CHALLENGES.json OUT_DIR --lm6 R59_LM6.bin [--procs 4]
"""
import argparse
import collections
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
P33 = HERE.parent
ROOT = P33.parents[1]
sys.path.insert(0, str(HERE))
import classify33 as C  # noqa: E402
import lm33 as L  # noqa: E402

SOLVER_ID = "p33-solver-v2"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def protocol_ok():
    bad = []
    for line in (P33 / "PROTOCOL.sha256").read_text().splitlines():
        if line.strip():
            h, name = line.split(maxsplit=1)
            name = name.lstrip("*").strip()
            if sha(ROOT / name) != h:
                bad.append(name)
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("challenges")
    ap.add_argument("out_dir")
    ap.add_argument("--lm6", required=True)
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    bad = protocol_ok()
    if bad:
        raise SystemExit(f"refusing: files differ from PROTOCOL.sha256: {bad}")
    if not L.lm6_sha_ok(a.lm6):
        raise SystemExit("refusing: order-6 model does not match r59/blind/LM_SHA256")
    frozen = json.loads((P33 / "FROZEN.json").read_text())
    ch = json.loads(Path(a.challenges).read_text())
    if ch.get("menu") != frozen["menu"]:
        raise SystemExit(f"refusing: challenges are menu {ch.get('menu')}, frozen menu is {frozen['menu']}")
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    feats = out / "features.jsonl"
    if feats.exists() or (out / "answers.json").exists():
        raise SystemExit("refusing to overwrite an earlier run")
    r = subprocess.run([sys.executable, "-I", str(HERE / "pilot33.py"), a.challenges, str(feats),
                        "--procs", str(a.procs), "--lm6", a.lm6], capture_output=True, text=True)
    (out / "features.log").write_text(r.stdout + r.stderr)
    if r.returncode != 0:
        raise SystemExit("feature run failed; see features.log")
    cal = json.loads((HERE / "CAL.json").read_text())
    rows = C.load_features(feats)
    ids = [x["id"] for x in ch["challenges"]]
    if sorted(x["id"] for x in rows) != sorted(ids):
        raise SystemExit("features do not cover the challenges exactly")
    answers = [C.answer_one(x, cal) for x in rows]
    doc = {"schema": "p33-answers-v1", "solver": SOLVER_ID, "protocol_sha256": sha(P33 / "PROTOCOL.sha256"),
           "challenges_sha256": sha(a.challenges), "features_sha256": sha(feats), "cal_sha256": sha(HERE / "CAL.json"),
           "c_star": frozen["c_star"], "answers": answers}
    (out / "answers.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    secs = [sum(x["secs"].values()) for x in rows]
    labels = collections.Counter(x["family"] for x in answers)
    conf = collections.Counter(x["family"] for x in answers if x.get("confidence", 0) >= frozen["c_star"])
    log = [f"solver {SOLVER_ID}; {len(answers)} challenges; menu {ch['menu']}",
           f"labels: {dict(sorted(labels.items()))}",
           f"confident (>= c* {frozen['c_star']}): {dict(sorted(conf.items()))}",
           f"CPU s per challenge: max {max(secs):.1f}, median {sorted(secs)[len(secs) // 2]:.1f} "
           f"(budget {frozen['cpu_budget_s']})",
           f"answers.json sha256 {sha(out / 'answers.json')}"]
    (out / "solver_log.txt").write_text("\n".join(log) + "\n")
    print("\n".join(log))


if __name__ == "__main__":
    main()
