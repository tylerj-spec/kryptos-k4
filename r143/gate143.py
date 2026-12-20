#!/usr/bin/env python3
"""R143 synthetic gate (no K4 input): G1 planted recovery, G2 independent per-setting check, G3 chance counts.
Writes r143/gate/GATE.json."""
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
import exact143 as X  # noqa: E402

AZ, POS = X.AZ, X.POS
SEED = 143100
N_PLANT, N_RAND_G2, N_RAND_G3 = 300, 60, 200


def load_msgs():
    d = json.loads((ROOT / "k4kit/data/reference_messages.json").read_text())
    return d["calibration"] + d["r20_templates"]


MSGS = load_msgs()


def cell_parts(cell):
    side, f, op, cv, kp = X.CELLS[cell]
    return side, X.FNAMES[f], X.OPS[op], cv, X.KP[kp]


def key_value(kp, cv, fname, t):
    w, r = kp
    ch = w[(t + r) % len(w)]
    return X.FIXED[fname].index(ch) if cv == 0 else AZ.index(ch)


def sub(letter, k, side, fname, op, free):
    """Forward substitution. side 0: cipher alphabet free (free = cipher alphabet string); side 1: plaintext alphabet
    free (free = plaintext alphabet string)."""
    Fx = X.FIXED[fname]
    if side == 0:
        P = Fx.index(letter)
        return free[{"VIG": P + k, "VARB": P - k, "BEAU": k - P}[op] % 26]
    P = free.index(letter)
    return Fx[{"VIG": P + k, "VARB": P - k, "BEAU": k - P}[op] % 26]


def encrypt(pt, ro, cell, free):
    side, fname, op, cv, kp = cell_parts(cell)
    perm = X.PERMS[ro % len(X.PERMS)]
    order = X.ORDERS[ro // len(X.PERMS)]
    if order == "S_then_T":
        x = [sub(pt[i], key_value(kp, cv, fname, i), side, fname, op, free) for i in range(97)]
        return "".join(x[perm[j]] for j in range(97))
    y = [pt[perm[j]] for j in range(97)]
    return "".join(sub(y[j], key_value(kp, cv, fname, j), side, fname, op, free) for j in range(97))


def text(rng):
    s = "".join(MSGS[rng.randrange(len(MSGS))] for _ in range(3))
    o = rng.randrange(len(s) - 97)
    return s[o:o + 97]


def brute(ct, crib, ro, cell, mode):
    """Independent per-setting check: pins on the free alphabet built by forward reasoning, tested with dictionaries."""
    side, fname, op, cv, kp = cell_parts(cell)
    perm = X.PERMS[ro % len(X.PERMS)]
    order = X.ORDERS[ro // len(X.PERMS)]
    where = {perm[j]: j for j in range(97)}                   # plaintext position -> ciphertext position
    Fx = X.FIXED[fname]

    def pins(skip):
        out = []
        for i in POS:
            if i == skip:
                continue
            j = where[i]
            k = key_value(kp, cv, fname, i if order == "S_then_T" else j)
            c, p = ct[j], crib[i]
            if side == 0:                                     # free cipher alphabet: rank -> letter c
                P = Fx.index(p)
                out.append(({"VIG": P + k, "VARB": P - k, "BEAU": k - P}[op] % 26, c))
            else:                                             # free plaintext alphabet: letter p -> rank
                C = Fx.index(c)
                out.append((p, {"VIG": C - k, "VARB": C + k, "BEAU": k - C}[op] % 26))
        return out

    def ok(skip):
        fwd, back = {}, {}
        for a, b in pins(skip):
            if fwd.setdefault(a, b) != b or back.setdefault(b, a) != a:
                return False
        return True
    if mode == "E0":
        return ok(None)
    return ok(None) or any(ok(i) for i in POS)


def rand_item(rng):
    return rng.randrange(X.R), rng.randrange(len(X.CELLS)), rng.choice(["E0", "DROP"])


def job_plant(i):
    rng = random.Random(f"{SEED}-plant-{i}")
    ro, cell = rng.randrange(X.R), rng.randrange(len(X.CELLS))
    free = "".join(rng.sample(AZ, 26))
    pt = text(rng)
    ct = encrypt(pt, ro, cell, free)
    crib = {j: pt[j] for j in POS}
    mode = "DROP" if rng.random() < 1 / 3 else "E0"
    if mode == "DROP":
        j = rng.choice(POS)
        crib[j] = rng.choice([ch for ch in AZ if ch != pt[j]])
    main_true, brute_true = X.probe(ct, crib, ro, cell, mode), brute(ct, crib, ro, cell, mode)
    dis = 0
    for _ in range(20):
        r2, c2, m2 = rand_item(rng)
        dis += X.probe(ct, crib, r2, c2, m2) != brute(ct, crib, r2, c2, m2)
    return {"i": i, "mode": mode, "ro": ro, "cell": cell, "main_true": main_true, "brute_true": brute_true, "g2_disagree": dis}


def rand_ct(rng):
    ct = "".join(rng.choice(AZ) for _ in range(97))
    m = MSGS[rng.randrange(len(MSGS))]
    return ct, {j: m[j] for j in POS}


def job_g2(i):
    rng = random.Random(f"{SEED}-g2-{i}")
    ct, crib = rand_ct(rng)
    dis = 0
    for _ in range(100):
        r2, c2, m2 = rand_item(rng)
        dis += X.probe(ct, crib, r2, c2, m2) != brute(ct, crib, r2, c2, m2)
    return dis


def job_g3(i):
    rng = random.Random(f"{SEED}-g3-{i}")
    ct, crib = rand_ct(rng)
    return X.counts(ct, crib)


def main():
    t0 = time.time()
    (HERE / "gate").mkdir(exist_ok=True)
    X.lib()
    with Pool(2) as pool:
        plants = pool.map(job_plant, range(N_PLANT))
        g2 = pool.map(job_g2, range(N_RAND_G2))
        g3 = pool.map(job_g3, range(N_RAND_G3))
    by_mode = {}
    for p in plants:
        b = by_mode.setdefault(p["mode"], [0, 0])
        b[0] += 1
        b[1] += p["main_true"]
    g1 = {"plants": len(plants), "main_true": sum(p["main_true"] for p in plants),
          "brute_true": sum(p["brute_true"] for p in plants), "by_mode": by_mode}
    g2s = {"plant_items_disagree": sum(p["g2_disagree"] for p in plants),
           "plant_true_disagree": sum(p["main_true"] != p["brute_true"] for p in plants),
           "random_items": 100 * N_RAND_G2, "random_disagree": sum(g2)}
    g3s = {m: {"total_feasible": sum(x[m]["TOTAL"] for x in g3), "ciphertexts_with_any": sum(x[m]["TOTAL"] > 0 for x in g3),
               "max": max(x[m]["TOTAL"] for x in g3)} for m in ("E0", "DROP")}
    go = g1["main_true"] == N_PLANT and g2s["plant_items_disagree"] == 0 and g2s["plant_true_disagree"] == 0 \
        and g2s["random_disagree"] == 0
    gate = {"schema": "r143-gate-v1", "seed": SEED, "verdict": "GO" if go else "NO-GO", "G1": g1, "G2": g2s, "G3": g3s,
            "G3_counts": g3, "plants": plants,
            "source_sha256": {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in ("drk.c", "exact143.py", "gate143.py")},
            "wall_seconds": round(time.time() - t0, 1)}
    (HERE / "gate/GATE.json").write_text(json.dumps(gate, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"verdict": gate["verdict"], "G1": g1, "G2": g2s, "G3": g3s, "wall": gate["wall_seconds"]}, indent=1))


if __name__ == "__main__":
    main()
