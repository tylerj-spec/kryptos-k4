#!/usr/bin/env python3
"""R144 synthetic gate (no K4 input). G1 planted recovery; G2 agreement with R87's and R88's original exact-check
functions on a virtual ciphertext carrying phase and mode; G3 chance counts. Writes r144/gate/GATE.json."""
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
sys.path.insert(0, str(ROOT / "r87"))
sys.path.insert(0, str(ROOT / "r88"))
import exact144 as X  # noqa: E402
import rotor87  # noqa: E402
import rq88  # noqa: E402

AZ, POS = X.AZ, X.POS
SEED = 144100
N_PLANT, N_RAND_G2, N_RAND_G3 = 300, 60, 200
MSGS = None


def msgs():
    global MSGS
    if MSGS is None:
        d = json.loads((ROOT / "k4kit/data/reference_messages.json").read_text())
        MSGS = d["calibration"] + d["r20_templates"]
    return MSGS


def text(rng, n):
    s = "".join(msgs()[rng.randrange(len(msgs()))] for _ in range(3))
    o = rng.randrange(len(s) - n)
    return s[o:o + n]


def rand_setting(rng):
    fam = rng.choice(["RQ_CA", "RQ_PA", "RQ_CA", "RQ_PA", "RX"])
    n = rng.randrange(1, 97)
    r = rng.randrange(n)
    if fam == "RX":
        return fam, rng.choice(X.A4), rng.choice(X.A4), rng.choice([1, -1]), n, r
    return fam, rng.choice(X.A4), None, rng.randrange(1, 26), n, r


def plant(rng):
    fam, a, b, d, n, r = rand_setting(rng)
    mode = rng.choice(["DROP", "X-1", "X+1", "X-2", "X+2", "Y-1", "Y+1"]) if rng.random() < 2 / 3 else "E0"
    k = {"X-1": 1, "X-2": 2, "X+1": -1, "X+2": -2}.get(mode, 0)      # +: original longer (drops), -: shorter (inserts)
    pt = text(rng, 97 + k)
    ystep, ey = ({"Y-1": -1, "Y+1": 1}.get(mode, 0), rng.randrange(34, 64))
    W = list(range(26))
    rng.shuffle(W)
    out = []
    for i, ch in enumerate(pt):
        st = i + (ystep if i >= ey else 0)
        s = (d * ((st + r) // n)) % 26
        if fam == "RQ_CA":
            out.append(AZ[W[(X.ALPH[a].index(ch) + s) % 26]])
        elif fam == "RQ_PA":
            out.append(X.ALPH[a][(W[AZ.index(ch)] + s) % 26])
        else:
            out.append(X.ALPH[b][(W[(X.ALPH[a].index(ch) + s) % 26] - s) % 26])
    c = out
    es = sorted(rng.sample(range(34, 63), abs(k)), reverse=True)
    for e in es:
        if k > 0:
            del c[e]
        else:
            c.insert(e, rng.choice(AZ))
    ct = "".join(c)
    assert len(ct) == 97, (mode, len(ct))
    crib = {i: pt[i] for i in POS}
    if mode == "DROP":
        j = rng.choice(POS)
        crib[j] = rng.choice([x for x in AZ if x != pt[j]])
    return ct, crib, mode, (fam, a, b, d, n, r)


def original(ct, crib, mode, setting):
    """R87/R88's own exact_check on a virtual ciphertext: letter for published i placed at (state index + r)."""
    fam, a, b, d, n, r = setting
    j, t = X.indices("E0" if mode == "DROP" else mode)
    v = {}
    for jj, tt in zip(j, t):
        v[int(tt) + r] = ct[int(jj)]
    V = "".join(v.get(i, "?") for i in range(max(v) + 1))
    items = [(int(tt) + r, crib[i]) for i, tt in zip(POS, t)]

    def ok(skip):
        pos = [q for k, (q, _) in enumerate(items) if k != skip]
        let = [ltr for k, (_, ltr) in enumerate(items) if k != skip]
        if fam == "RX":
            return rotor87.exact_check(V, pos, let, a, b, n, d)[0]
        return rq88.exact_check(V, pos, let, "CA" if fam == "RQ_CA" else "PA", a, n, d)[0]
    if mode == "DROP":
        return ok(None) or any(ok(k) for k in range(len(items)))
    return ok(None)


def main_one(ct, crib, mode, setting):
    fam, a, b, d, n, r = setting
    return X.status_one(ct, crib, mode, fam, a, b, d, n, r)


def job_plant(i):
    rng = random.Random(f"{SEED}-plant-{i}")
    ct, crib, mode, st = plant(rng)
    m, o = main_one(ct, crib, mode, st), original(ct, crib, mode, st)
    dis = 0
    for _ in range(20):
        s2, md = rand_setting(rng), rng.choice(X.MODES)
        dis += main_one(ct, crib, md, s2) != original(ct, crib, md, s2)
    return {"i": i, "mode": mode, "fam": st[0], "main_true": m, "orig_true": o, "g2_disagree": dis}


def rand_ct(rng):
    ct = "".join(rng.choice(AZ) for _ in range(97))
    m = msgs()[rng.randrange(len(msgs()))]
    return ct, {j: m[j] for j in POS}


def job_g2(i):
    rng = random.Random(f"{SEED}-g2-{i}")
    ct, crib = rand_ct(rng)
    dis = 0
    for _ in range(100):
        s2, md = rand_setting(rng), rng.choice(X.MODES)
        dis += main_one(ct, crib, md, s2) != original(ct, crib, md, s2)
    return dis


def job_g3(i):
    rng = random.Random(f"{SEED}-g3-{i}")
    ct, crib = rand_ct(rng)
    return X.counts(ct, crib)


def main():
    t0 = time.time()
    (HERE / "gate").mkdir(exist_ok=True)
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
          "orig_true": sum(p["orig_true"] for p in plants), "by_mode": by_mode,
          "by_family": {f: sum(p["fam"] == f for p in plants) for f in ("RQ_CA", "RQ_PA", "RX")}}
    g2s = {"plant_items_disagree": sum(p["g2_disagree"] for p in plants),
           "plant_true_disagree": sum(p["main_true"] != p["orig_true"] for p in plants),
           "random_items": 100 * N_RAND_G2, "random_disagree": sum(g2)}
    g3s = {m: {"total_feasible": sum(x[m]["TOTAL"] for x in g3), "ciphertexts_with_any": sum(x[m]["TOTAL"] > 0 for x in g3),
               "max": max(x[m]["TOTAL"] for x in g3)} for m in X.MODES}
    go = g1["main_true"] == N_PLANT and g2s["plant_items_disagree"] == 0 and g2s["plant_true_disagree"] == 0 \
        and g2s["random_disagree"] == 0
    gate = {"schema": "r144-gate-v1", "seed": SEED, "verdict": "GO" if go else "NO-GO", "G1": g1, "G2": g2s, "G3": g3s,
            "G3_counts": g3, "plants": plants,
            "source_sha256": {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in ("exact144.py", "gate144.py")},
            "wall_seconds": round(time.time() - t0, 1)}
    (HERE / "gate/GATE.json").write_text(json.dumps(gate, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"verdict": gate["verdict"], "G1": g1, "G2": g2s, "G3": g3s, "wall": gate["wall_seconds"]}, indent=1))


if __name__ == "__main__":
    main()
