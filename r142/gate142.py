#!/usr/bin/env python3
"""R142 synthetic gate (no K4 input): G1 planted recovery, G2 independent per-setting check, G3 chance counts.
Writes r142/gate/GATE.json."""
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
import exact142 as X  # noqa: E402

RX, AZ, POS = X.RX, X.AZ, X.POS
SEED = 142100
N_PLANT, N_RAND_G2, N_RAND_G3 = 300, 60, 200


def load_msgs():
    d = json.loads((ROOT / "k4kit/data/reference_messages.json").read_text())
    return d["calibration"] + d["r20_templates"]


MSGS = load_msgs()


def text(rng, n):
    s = "".join(MSGS[rng.randrange(len(MSGS))] for _ in range(3))
    o = rng.randrange(len(s) - n)
    return s[o:o + n]


def wirings(variant, free):
    k, rot = variant.split("/")
    return (X.KEYED[k], free) if rot == "R1" else (free, X.KEYED[k])


def plant(rng):
    li = rng.randrange(len(X.LAB))
    variant = "/".join(rng.choice(X.VARIANTS))
    free = list(range(26))
    rng.shuffle(free)
    W1, W2 = wirings(variant, free)
    mode = rng.choice(["DROP", "X-1", "X+1"]) if rng.random() < 2 / 3 else "E0"
    n_orig = {"X-1": 98, "X+1": 96}.get(mode, 97)
    pt = text(rng, n_orig)
    c = list(RX.encrypt(pt, W1, W2, *X.LAB[li]))
    e = rng.randrange(34, 63)
    if mode == "X-1":
        del c[e]
    elif mode == "X+1":
        c.insert(e, rng.choice(AZ))
    ct = "".join(c)
    assert len(ct) == 97
    crib = {j: pt[j] for j in POS}
    if mode == "DROP":
        j = rng.choice(POS)
        crib[j] = rng.choice([ch for ch in AZ if ch != pt[j]])
    return ct, crib, li, variant, mode


# ------------------------------------------------------------------ independent check on the wiring itself
def brute_one(ct, crib, mode, li, variant):
    ei, eo, n, r, h, d1, d2 = X.LAB[li]
    s1, s2 = RX.shifts(97, n, r, h, d1, d2)
    k, rot = variant.split("/")
    K = X.KEYED[k]
    Kinv = RX.inverse(K)
    cpos = dict(zip(POS, X.cipher_positions("E0" if mode == "DROP" else mode)))

    def ok(skip):
        w = {}
        for j in POS:
            if j == skip:
                continue
            P, C = RX.IDX[ei][crib[j]], RX.IDX[eo][ct[cpos[j]]]
            if rot == "R1":                                  # free W2: W2[(M + s2)] = C + s2
                m = (K[(P + s1[j]) % 26] - s1[j]) % 26
                dom, rng_ = (m + s2[j]) % 26, (C + s2[j]) % 26
            else:                                            # free W1: W1[P + s1] = M + s1
                m = (Kinv[(C + s2[j]) % 26] - s2[j]) % 26
                dom, rng_ = (P + s1[j]) % 26, (m + s1[j]) % 26
            if w.setdefault(dom, rng_) != rng_:
                return False
        return len(set(w.values())) == len(w)
    if mode == "DROP":
        return ok(None) or any(ok(j) for j in POS)
    return ok(None)


class Cache:
    def __init__(self, ct, crib):
        self.ct, self.crib, self.p = ct, crib, {}

    def main(self, mode, li, variant):
        key = "E0" if mode == "DROP" else mode
        if key not in self.p:
            self.p[key] = X.pins(self.ct, self.crib, key)
        node, val = self.p[key][tuple(variant.split("/"))]
        return bool(X.feasible(node[li:li + 1], val[li:li + 1], drop=(mode == "DROP"))[0])


def rand_item(rng):
    return rng.choice(X.MODES), rng.randrange(len(X.LAB)), "/".join(rng.choice(X.VARIANTS))


def job_plant(i):
    rng = random.Random(f"{SEED}-plant-{i}")
    ct, crib, li, variant, mode = plant(rng)
    c = Cache(ct, crib)
    main_true = c.main(mode, li, variant)
    brute_true = brute_one(ct, crib, mode, li, variant)
    dis = 0
    for _ in range(20):
        md, l2, v2 = rand_item(rng)
        dis += c.main(md, l2, v2) != brute_one(ct, crib, md, l2, v2)
    return {"i": i, "mode": mode, "variant": variant, "main_true": main_true, "brute_true": brute_true, "g2_disagree": dis}


def rand_ct(rng):
    ct = "".join(rng.choice(AZ) for _ in range(97))
    m = MSGS[rng.randrange(len(MSGS))]
    return ct, {j: m[j] for j in POS}


def job_g2(i):
    rng = random.Random(f"{SEED}-g2-{i}")
    ct, crib = rand_ct(rng)
    c = Cache(ct, crib)
    dis = feas = 0
    for _ in range(100):
        md, li, v = rand_item(rng)
        a, b = c.main(md, li, v), brute_one(ct, crib, md, li, v)
        dis += a != b
        feas += a
    return {"i": i, "disagree": dis, "main_feasible": feas}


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
          "brute_true": sum(p["brute_true"] for p in plants), "by_mode": by_mode}
    g2s = {"plant_items_disagree": sum(p["g2_disagree"] for p in plants),
           "plant_true_disagree": sum(p["main_true"] != p["brute_true"] for p in plants),
           "random_items": 100 * N_RAND_G2, "random_disagree": sum(x["disagree"] for x in g2),
           "random_main_feasible": sum(x["main_feasible"] for x in g2)}
    g3s = {m: {"total_feasible": sum(x[m]["TOTAL"] for x in g3), "ciphertexts_with_any": sum(x[m]["TOTAL"] > 0 for x in g3),
               "max": max(x[m]["TOTAL"] for x in g3)} for m in X.MODES}
    go = g1["main_true"] == N_PLANT and g2s["plant_items_disagree"] == 0 and g2s["plant_true_disagree"] == 0 \
        and g2s["random_disagree"] == 0
    gate = {"schema": "r142-gate-v1", "seed": SEED, "verdict": "GO" if go else "NO-GO", "G1": g1, "G2": g2s, "G3": g3s,
            "G3_counts": g3, "plants": plants,
            "source_sha256": {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in ("exact142.py", "gate142.py")},
            "wall_seconds": round(time.time() - t0, 1)}
    (HERE / "gate/GATE.json").write_text(json.dumps(gate, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"verdict": gate["verdict"], "G1": g1, "G2": g2s, "G3": g3s, "wall": gate["wall_seconds"]}, indent=1))


if __name__ == "__main__":
    main()
