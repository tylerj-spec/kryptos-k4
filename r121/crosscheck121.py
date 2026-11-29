#!/usr/bin/env python3
"""R121 post-freeze cross-check (PREREGISTRATION section 4): the reference r121/ref121.py recomputes the 8 primary
vectors (verdict, feasible-state count, DROP verdict) and 50 randomly drawn other vectors (seed 1210902; exact verdict)
from the frozen aggregates and the published letters; 3 worker processes. Usage: python3 -I r121/crosscheck121.py OUT.json"""
import ast
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE)]
import ref121 as RF  # noqa: E402

CT_SHA = "2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3"
CLUE_SHA = "63121ceaddaa577427dec10d169975a96b6c21c9e4f344ccc7d4c4064650425b"
SEED, N_OTHER, WORKERS = 1210902, 50, 3
CT, OBS = None, None


def check(job):
    row, primary = job
    a = tuple(int(t) for t in row["vector"].split(","))
    f, nf = RF.decide(CT, OBS, a, count=primary)
    got = {"vector": row["vector"], "c121": "FEASIBLE" if f else "EXCL"}
    if primary:
        got["feasible_states"] = nf
        got["c121_drop"] = ("NOT_EXCLUDED" if f else
                            "EXCL" if any(RF.decide(CT, OBS, a, drop=q)[0] for q in sorted(OBS)) else "EXCL_DROP")
    return got


def main():
    import multiprocessing as mp
    global CT, OBS
    out = Path(sys.argv[1])
    for line in (HERE / "k4/FROZEN.sha256").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"REFUSED: frozen file changed: {name}")
    raw = (ROOT / "r39/ic_gate/k4_ciphertext.txt").read_bytes()
    if hashlib.sha256(raw).hexdigest() != CT_SHA:
        raise SystemExit("REFUSED: ciphertext changed")
    CT = raw.decode("ascii").strip()
    path = ROOT / "r73/sealed/reveal_k4.py"
    if hashlib.sha256(path.read_bytes()).hexdigest() != CLUE_SHA:
        raise SystemExit("REFUSED: clue source changed")
    clues = [ast.literal_eval(n.value) for n in ast.parse(path.read_text()).body
             if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CLUES" for t in n.targets)][0]
    OBS = {s + i: ch for s, text in clues for i, ch in enumerate(text)}
    rows = json.loads((HERE / "k4/AGGREGATES.json").read_text())["vectors"]
    prim = [r for r in rows if "feasible_states" in r]
    others = random.Random(SEED).sample([r for r in rows if "feasible_states" not in r], N_OTHER)
    jobs = [(r, True) for r in prim] + [(r, False) for r in others]
    with mp.get_context("fork").Pool(WORKERS) as pool:
        got = list(pool.imap(check, jobs))
    dis = []
    for (row, primary), g in zip(jobs, got):
        keys = ("c121", "feasible_states", "c121_drop") if primary else ("c121",)
        if any(row[k] != g[k] for k in keys):
            dis.append({"vector": row["vector"], "frozen": {k: row[k] for k in keys}, "reference": g})
    res = {"primary": len(prim), "others": N_OTHER, "disagreements": len(dis), "rows": dis, "agree": not dis}
    out.write_text(json.dumps(res, indent=1) + "\n")
    print("cross-check", "AGREE" if not dis else "DISAGREE", len(jobs), "vectors", len(dis), "disagreements")


if __name__ == "__main__":
    main()
