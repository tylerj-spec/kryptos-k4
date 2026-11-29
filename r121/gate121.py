#!/usr/bin/env python3
"""R121 sealed synthetic gate (PREREGISTRATION section 3, with Amendment 1's per-state G3). Synthetic only: reads no K4 file and no published letter or
position. Usage: python3 -I r121/gate121.py OUT.json"""
import hashlib
import itertools
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "r116"), str(ROOT / "r115")]
import complete121 as C  # noqa: E402
import ref121 as RF  # noqa: E402
import gate116 as G6  # noqa: E402
import x115 as X  # noqa: E402

SEED = 1210901
STRUCT2 = [(1, 1), (0, 1), (2, 25)]
SOURCES = ("complete121.py", "ref121.py", "gate121.py", "run_target121.py", "evaluate121.py", "crosscheck121.py")


def g1_job(job):
    ct, hyp, h2, a = job
    return C.verdict(ct, hyp, a, with_drop=False) == "EXCL", C.verdict(ct, h2, a) == "EXCL_DROP"


def g2_job(job):
    ct, hyp, a, vx = job
    return vx, C.verdict(ct, hyp, a, with_drop=False)


def compare_states(ct, hyp, a, states, drop=None):
    """(states both implementations decided, disagreements among them, states the reference left undecided)."""
    Qall = sorted(hyp)
    t0, last = Qall[0], Qall[-1]
    Q = [n for n in Qall if n != drop]
    both = dis = undec = 0
    for st in states:
        c = C.feasible_state(ct, hyp, Q, C.keys_at(a, t0, last, st))
        r = RF.state_feasible(ct, hyp, a, st, drop)
        if c is None or r is None:
            undec += r is None
            continue
        both += 1
        dis += c != r
    return both, dis, undec


def g3_job(job):
    """Amendment 1: per-state comparison on every C121-feasible state (up to 200), 200 random states, and 100 random
    states with one equation dropped."""
    k, ct, hyp, a, q = job
    rng = random.Random(SEED * 1000 + k)
    sp = list(itertools.product(range(26), repeat=len(a) + 1))
    states = C.feasible_states(ct, hyp, a, limit=200) + rng.sample(sp, 200)
    b1, d1, u1 = compare_states(ct, hyp, a, states)
    b2, d2, u2 = compare_states(ct, hyp, a, rng.sample(sp, 100), drop=q)
    return b1 + b2, d1 + d2, u1 + u2, len(states) + 100


def main():
    import multiprocessing as mp
    out = Path(sys.argv[1])
    rng = random.Random(SEED)
    txt = G6.corpus()
    t0w, t0c = time.time(), time.process_time()
    rep = {"round": "R121", "gate_type": "EXACT_CHECKER_CORRECTNESS", "seed": SEED, "workers": 3}

    j1 = []
    for i in range(200):
        if i < 150:
            a = STRUCT2[i % 3] if i < 25 else (rng.randrange(26), rng.randrange(26))
        else:
            a = (rng.randrange(26),)
        ct, hyp, pt, Q = G6.plant(rng, txt, a)
        q = rng.choice(Q)
        h2 = dict(hyp)
        h2[q] = rng.choice([c for c in G6.AZ if c != pt[q]])
        j1.append((ct, hyp, h2, a))
    j2 = []
    for _ in range(20):
        pt = G6.window(rng, txt)
        ct = "".join(rng.choice(G6.AZ) for _ in range(97))
        hyp = {n: pt[n] for n in G6.mask(rng)}
        K = X.Checker(ct, hyp)
        for _ in range(30):
            a = (rng.randrange(26), rng.randrange(26))
            j2.append((ct, hyp, a, K.verdict(a)))
    j3 = []
    for _ in range(30):
        pt = G6.window(rng, txt)
        ct = "".join(rng.choice(G6.AZ) for _ in range(97))
        hyp = {n_: pt[n_] for n_ in G6.mask(rng)}
        K = X.Checker(ct, hyp)
        cand = [(rng.randrange(26), rng.randrange(26)) for _ in range(40)]
        opens = [a for a in cand if K.verdict(a) == "OPEN"]
        j3.append((len(j3), ct, hyp, opens[0] if opens else cand[0], rng.choice(sorted(hyp))))
    with mp.get_context("fork").Pool(3) as pool:
        r1 = list(pool.imap(g1_job, j1))
        r2 = list(pool.imap(g2_job, j2))
        r3 = list(pool.imap(g3_job, j3))
    unsound, drop_unsound = sum(a for a, _ in r1), sum(b for _, b in r1)
    rep["G1_soundness"] = {"plants": len(j1), "true_vector_excluded": unsound, "wrong_letter_excl_drop": drop_unsound,
                           "pass": unsound == 0 and drop_unsound == 0}
    viol = sum(vx != "OPEN" and vc == "FEASIBLE" for vx, vc in r2)
    rep["G2_implication"] = {"cells": len(r2), "x115_excl_but_c121_feasible": viol,
                             "c121_undecided": sum(vc == "UNDECIDED" for _, vc in r2),
                             "x115_open": sum(vx == "OPEN" for vx, _ in r2),
                             "x115_open_c121_excl": sum(vx == "OPEN" and vc == "EXCL" for vx, vc in r2),
                             "pass": viol == 0}
    both, dis, undec, tot = (sum(x[i] for x in r3) for i in range(4))
    rep["G3_two_implementations"] = {"cells": len(r3), "states_compared": tot, "states_both_decided": both,
                                     "reference_undecided": undec, "disagreements": dis,
                                     "pass": dis == 0 and both >= 0.9 * tot}

    rep["status"] = "COMPLETE"
    rep["gate_verdict"] = "GO" if all(rep[g]["pass"] for g in ("G1_soundness", "G2_implication",
                                                                 "G3_two_implementations")) else "NO-GO"
    rep["wall_s"], rep["cpu_s_parent"] = round(time.time() - t0w, 2), round(time.process_time() - t0c, 2)
    rep["source_sha256"] = {s: hashlib.sha256((HERE / s).read_bytes()).hexdigest() for s in SOURCES}
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(rep["gate_verdict"], json.dumps({g: rep[g] for g in ("G1_soundness", "G2_implication",
                                                               "G3_two_implementations")}))


if __name__ == "__main__":
    main()
