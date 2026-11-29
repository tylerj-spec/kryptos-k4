#!/usr/bin/env python3
"""R121 post-freeze cross-check (PREREGISTRATION section 4 as changed by Amendment 1): per-state comparison of C121 with
the reference r121/ref121.py on K4, from the frozen aggregates and the published letters:
  primary 8 vectors: every C121-feasible state (up to 500) and 1,000 random states each;
  50 randomly drawn other vectors (seed 1210902): 300 random states each;
and, for every frozen FEASIBLE primary vector, the reference must confirm at least one C121-feasible state.
3 worker processes. Usage: python3 -I r121/crosscheck121.py OUT.json"""
import ast
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE)]
import complete121 as C  # noqa: E402
import ref121 as RF  # noqa: E402

CT_SHA = "2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3"
CLUE_SHA = "63121ceaddaa577427dec10d169975a96b6c21c9e4f344ccc7d4c4064650425b"
SEED, N_OTHER, WORKERS = 1210902, 50, 3
CT, OBS = None, None


def check(job):
    k, row, primary = job
    a = tuple(int(t) for t in row["vector"].split(","))
    rng = random.Random(SEED * 1000 + k)
    sp = list(itertools.product(range(26), repeat=len(a) + 1))
    fs = C.feasible_states(CT, OBS, a, limit=500) if primary else []
    states = fs + rng.sample(sp, 1000 if primary else 300)
    Qall = sorted(OBS)
    t0, last = Qall[0], Qall[-1]
    both = dis = undec = confirmed = 0
    for i, st in enumerate(states):
        c = C.feasible_state(CT, OBS, Qall, C.keys_at(a, t0, last, st))
        r = RF.state_feasible(CT, OBS, a, st)
        if r is None:
            undec += 1
        if c is None or r is None:
            continue
        both += 1
        dis += c != r
        confirmed += i < len(fs) and r is True
    ok_feasible = row["c121"] != "FEASIBLE" or not primary or confirmed > 0
    return {"vector": row["vector"], "primary": primary, "states": len(states), "both_decided": both,
            "reference_undecided": undec, "disagreements": dis, "c121_feasible_states_checked": len(fs),
            "reference_confirmed_feasible": confirmed, "feasible_verdict_confirmed": ok_feasible}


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
    jobs = [(k, r, True) for k, r in enumerate(prim)] + [(len(prim) + k, r, False) for k, r in enumerate(others)]
    with mp.get_context("fork").Pool(WORKERS) as pool:
        got = list(pool.imap(check, jobs))
    tot = {k: sum(g[k] for g in got) for k in ("states", "both_decided", "reference_undecided", "disagreements")}
    agree = tot["disagreements"] == 0 and all(g["feasible_verdict_confirmed"] for g in got)
    res = {"vectors": len(got), "totals": tot, "rows": got, "agree": agree}
    out.write_text(json.dumps(res, indent=1) + "\n")
    print("cross-check", "AGREE" if agree else "DISAGREE", json.dumps(tot))


if __name__ == "__main__":
    main()
