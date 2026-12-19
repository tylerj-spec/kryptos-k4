#!/usr/bin/env python3
"""P35 stage 2 (draft): the single post-freeze comparison with the published letters. Never mounted in the solver
step. Refuses unless the frozen outputs and STAGE1.json are already committed in an ancestor of HEAD, so the
comparison cannot precede the freeze.

  python3 -I audit/p35/claude_review_20261219/postfreeze35.py RUN_DIR OUT.json

Reports X/24 for K4's primary O3 reading and, as a matched null, for each shuffle's O3 reading at the same positions
(add-one p). Writes the raw 97 letters, key and witness flag unedited. Changes nothing upstream.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "strictblind" / "sealed"))
from common import CLUES  # noqa: E402  0-based: 21-33 EASTNORTHEAST, 63-73 BERLINCLOCK


def committed(path):
    """True when PATH is tracked, unmodified, and its last commit is an ancestor of HEAD."""
    rel = str(Path(path).resolve().relative_to(ROOT))
    if subprocess.run(["git", "-C", str(ROOT), "diff", "--quiet", "HEAD", "--", rel]).returncode != 0:
        return False
    c = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%H", "--", rel],
                       capture_output=True, text=True).stdout.strip()
    return bool(c) and subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", c, "HEAD"]).returncode == 0


def matches(text):
    return sum(text[i] == ch for i, ch in CLUES.items())


def main():
    run, out = Path(sys.argv[1]), Path(sys.argv[2])
    need = ["challenges.json", "features.jsonl", "answers.json", "solver_log.txt", "STAGE1.json"]
    missing = [f for f in need if not committed(run / f)]
    if missing:
        raise SystemExit(f"refusing: not yet committed before this comparison: {missing}")
    s1 = json.loads((run / "STAGE1.json").read_text())
    feats = {r["id"]: r for r in map(json.loads, (run / "features.jsonl").read_text().splitlines()) if r}
    x = {cid: matches(r["cands"]["O3"]["plaintext"]) for cid, r in feats.items() if r["cands"].get("O3")}
    nulls = [v for cid, v in x.items() if cid != "K4"]
    ge = sum(v >= x["K4"] for v in nulls)
    prim = s1["primary"]
    doc = {"schema": "p35-stage2-v1", "outcome_stage1": s1["outcome_stage1"], "primary_raw_97": prim["plaintext"],
           "primary_key": prim["claim"], "primary_witness_97": s1["primary_witness_97"], "x_of_24": x["K4"],
           "null_ge": ge, "null_n": len(nulls), "null_p_add1": (1 + ge) / (1 + len(nulls)),
           "null_distribution": {str(k): nulls.count(k) for k in sorted(set(nulls))}}
    out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(s1["outcome_stage1"], f"{x['K4']}/24", "null p", doc["null_p_add1"])


if __name__ == "__main__":
    main()
