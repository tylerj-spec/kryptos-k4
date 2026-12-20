#!/usr/bin/env python3
"""R141 synthetic gate (no K4 input). G1 planted recovery, G2 agreement with independent brute-force checkers,
G3 chance rates on uniform random ciphertexts. Writes r141/gate/GATE.json."""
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
import exact141 as X  # noqa: E402

AZ, ALPHS, OPS, POS = X.AZ, X.ALPHS, X.OPS, X.POS
SEED = 141100
N_PLANT, N_RAND_G2, N_RAND_G3 = 300, 60, 200


# ------------------------------------------------------------------ forward encryption (independent of the checks)
def enc_letter(p, k, pa, ca, op):
    P = ALPHS[pa].index(p)
    return ALPHS[ca][{"VIG": P + k, "VARB": P - k, "BEAU": k - P}[op] % 26]


def carve(cprime, slips):
    """slips: list of (kind, e) on original indices, applied from the highest e down. 'drop' removes c'[e];
    'insert' puts a random letter before c'[e]."""
    c = list(cprime)
    for kind, e, extra in sorted(slips, key=lambda t: -t[1]):
        if kind == "drop":
            del c[e]
        else:
            c.insert(e, extra)
    return "".join(c)


def text(rng, n, msgs):
    s = "".join(msgs[rng.randrange(len(msgs))] for _ in range(3))
    o = rng.randrange(len(s) - n)
    return s[o:o + n]


def plant(rng, fam, msgs):
    """Returns (carved ct, crib dict, truth dict)."""
    modes = {"F13": ["E0"] * 2 + ["DROP", "X-1", "X+1", "X-2", "X+2", "Y-1", "Y+1"],
             "F14": ["E0"] * 2 + ["DROP", "X-1", "X+1", "X-2", "X+2"],
             "F17": ["E0"] * 2 + ["DROP", "SLIP_drop", "SLIP_insert"]}[fam]
    mode = rng.choice(modes) if rng.random() < 2 / 3 else "E0"
    nslip = {"X-1": 1, "X+1": 1, "X-2": 2, "X+2": 2, "SLIP_drop": 1, "SLIP_insert": 1}.get(mode, 0)
    kind = "drop" if mode in ("X-1", "X-2", "SLIP_drop") else "insert"
    n_orig = 97 + (nslip if kind == "drop" else -nslip)
    pt = text(rng, n_orig, msgs)
    pa, ca, op = rng.choice(list(ALPHS)), rng.choice(list(ALPHS)), rng.choice(OPS)
    truth = {"fam": fam, "mode": mode, "pa": pa, "op": op}
    if fam == "F13":
        m = rng.randrange(1, 27)
        r, s = rng.randrange(m), rng.randrange(1, 26)
        K = [rng.randrange(26) for _ in range(m)]
        ystep = {"Y-1": -1, "Y+1": 1}.get(mode, 0)
        ey = rng.randrange(34, 64)
        def key(j):
            kj = j + (ystep if j >= ey else 0)
            return (K[(kj + r) % m] + s * ((kj + r) // m)) % 26
        cprime = "".join(enc_letter(pt[j], key(j), pa, ca, op) for j in range(n_orig))
        truth.update(ca=ca, m=m, r=r, s=s)
    elif fam == "F14":
        ca = rng.choice(list(ALPHS))
        perm = list(AZ)
        rng.shuffle(perm)
        CA = "".join(perm)
        cprime = "".join(CA[{"VIG": ALPHS[pa].index(pt[j]) + d, "VARB": ALPHS[pa].index(pt[j]) - d,
                             "BEAU": d - ALPHS[pa].index(pt[j])}[op] % 26] for j in range(n_orig)
                         for d in [rng.randrange(10)])
    else:
        var = rng.choice("ab")
        L = rng.randrange(1, 74)
        perm = list(AZ)
        rng.shuffle(perm)
        CA = "".join(perm)
        cp = []
        for j in range(n_orig):
            if j < L:
                k = rng.randrange(26)
            else:
                k = CA.index(cp[j - L]) if var == "a" else ALPHS[pa].index(cp[j - L])
            P = ALPHS[pa].index(pt[j])
            cp.append(CA[{"VIG": P + k, "VARB": P - k, "BEAU": k - P}[op] % 26])
        cprime = "".join(cp)
        truth.update(var=var, L=L)
    slips = []
    for _ in range(nslip):
        e = rng.randrange(34, 63)
        while any(e == x[1] for x in slips):
            e = rng.randrange(34, 63)
        slips.append((kind, e, rng.choice(AZ)))
    ct = carve(cprime, slips)
    assert len(ct) == 97, (mode, len(ct))
    crib = {j: pt[j] for j in POS}
    if mode == "DROP":
        j = rng.choice(POS)
        crib[j] = rng.choice([ch for ch in AZ if ch != pt[j]])
        truth["dropped"] = j
    if slips and fam == "F17":
        truth["e"] = slips[0][1]
    return ct, crib, truth


# ------------------------------------------------------------------ independent brute-force checkers
def brute_f13(obs, pa, ca, op, m, r, s):
    """Solve each residue class by trying all 26 keyword values with forward encryption."""
    classes = {}
    for ki, c, p in obs:
        classes.setdefault((ki + r) % m, []).append((ki, c, p))
    for items in classes.values():
        if not any(all(enc_letter(p, (K + s * ((ki + r) // m)) % 26, pa, ca, op) == c for ki, c, p in items)
                   for K in range(26)):
            return False
    return True


def brute_f13_drop(obs, *a):
    return brute_f13(obs, *a) or any(brute_f13(obs[:i] + obs[i + 1:], *a) for i in range(len(obs)))


def brute_f14(obs, pa, op):
    """Backtracking assignment of cipher-alphabet ranks, checked by forward encryption with some digit 0-9."""
    letters = sorted({c for _, c, _ in obs})
    occ = {x: [p for _, c, p in obs if c == x] for x in letters}
    ok = {x: [v for v in range(26) if all(any((v - {"VIG": ALPHS[pa].index(p) + d, "VARB": ALPHS[pa].index(p) - d,
                                                     "BEAU": d - ALPHS[pa].index(p)}[op]) % 26 == 0
                                                for d in range(10)) for p in occ[x])] for x in letters}
    letters.sort(key=lambda x: len(ok[x]))

    def bt(i, used):
        if i == len(letters):
            return True
        return any(v not in used and bt(i + 1, used | {v}) for v in ok[letters[i]])
    return bt(0, frozenset())


def brute_f17(obs, pa, op, var, cap=50000):
    """Letter-by-letter backtracking over cipher ranks; every equation checked by forward encryption."""
    eqs = [(c, p, k) for c, p, k in obs if c is not None and k is not None]
    pool = sorted({c for c, _, _ in eqs} | ({k for _, _, k in eqs} if var == "a" else set()))
    nb = {x: set() for x in pool}
    for c, _, k in eqs:
        if var == "a":
            nb[c].add(k)
            nb[k].add(c)
    letters, seen = [], set()
    for start in sorted(pool, key=lambda x: -len(nb[x])):      # breadth-first order so equations close early
        if start in seen:
            continue
        q = [start]
        seen.add(start)
        while q:
            x = q.pop(0)
            letters.append(x)
            for y in sorted(nb[x]):
                if y not in seen:
                    seen.add(y)
                    q.append(y)
    nodes = [0]

    def holds(v):
        for c, p, k in eqs:
            if c in v and (var == "b" or k in v):
                kk = v[k] if var == "a" else ALPHS[pa].index(k)
                P = ALPHS[pa].index(p)
                if v[c] != {"VIG": P + kk, "VARB": P - kk, "BEAU": kk - P}[op] % 26:
                    return False
        return True

    def bt(i, v, used):
        nodes[0] += 1
        if nodes[0] > cap:
            raise TimeoutError
        if i == len(letters):
            return True
        for val in range(26):
            if val in used:
                continue
            v[letters[i]] = val
            if holds(v) and bt(i + 1, v, used | {val}):
                return True
            del v[letters[i]]
        return False
    try:
        return "SAT" if bt(0, {}, frozenset()) else "UNSAT"
    except TimeoutError:
        return "UNKNOWN"


# ------------------------------------------------------------------ main-path single-setting status
def main_status(fam, ct, crib, mode, setting):
    if fam == "F13":
        pa, ca, op, m, r, s = setting
        if mode == "DROP":
            return X.f13_probe(X.obs_shift(ct, crib, "E0"), (pa, ca, op), m, r, s, with_drop=True)
        return X.f13_probe(X.obs_shift(ct, crib, mode), (pa, ca, op), m, r, s)
    if fam == "F14":
        pa, op = setting
        if mode == "DROP":
            return any(X.f14_feasible(X.obs_shift(ct, crib, "E0", drop=j), pa, op) for j in POS)
        return X.f14_feasible(X.obs_shift(ct, crib, mode), pa, op)
    pa, op, var, L = setting
    lists = obs_lists_f17(ct, crib, mode, L)
    for ob in lists:
        st = ("SAT" if X.f17b_feasible(ob, pa, op) else "UNSAT") if var == "b" else X.f17a_status(ob, pa, op)
        if st == "SAT":
            return True
    return False


def obs_lists_f17(ct, crib, mode, L):
    if mode == "E0":
        return [X.obs_autokey(ct, crib, L)]
    if mode == "DROP":
        return [X.obs_autokey(ct, crib, L)] + [X.obs_autokey(ct, crib, L, drop=j) for j in POS]
    kind = "drop" if mode == "SLIP_drop" else "insert"
    return [X.obs_autokey(ct, crib, L, slip=(kind, e)) for e in X.SLIP_E]


def brute_status(fam, ct, crib, mode, setting):
    if fam == "F13":
        pa, ca, op, m, r, s = setting
        if mode == "DROP":
            return brute_f13_drop(X.obs_shift(ct, crib, "E0"), pa, ca, op, m, r, s)
        return brute_f13(X.obs_shift(ct, crib, mode), pa, ca, op, m, r, s)
    if fam == "F14":
        pa, op = setting
        if mode == "DROP":
            return any(brute_f14(X.obs_shift(ct, crib, "E0", drop=j), pa, op) for j in POS)
        return brute_f14(X.obs_shift(ct, crib, mode), pa, op)
    pa, op, var, L = setting
    res = [brute_f17(ob, pa, op, var) for ob in obs_lists_f17(ct, crib, mode, L)]
    if "SAT" in res:
        return True
    return None if "UNKNOWN" in res else False


MODES = {"F13": ["E0", "DROP", "X-1", "X+1", "X-2", "X+2", "Y-1", "Y+1"],
         "F14": ["E0", "DROP", "X-1", "X+1", "X-2", "X+2"],
         "F17": ["E0", "DROP", "SLIP_drop", "SLIP_insert"]}


def random_setting(rng, fam):
    if fam == "F13":
        m = rng.randrange(1, 27)
        return (rng.choice(list(ALPHS)), rng.choice(list(ALPHS)), rng.choice(OPS), m, rng.randrange(m), rng.randrange(1, 26))
    if fam == "F14":
        return (rng.choice(list(ALPHS)), rng.choice(OPS))
    return (rng.choice(list(ALPHS)), rng.choice(OPS), rng.choice("ab"), rng.randrange(1, 97))


def true_setting(t):
    if t["fam"] == "F13":
        return (t["pa"], t["ca"], t["op"], t["m"], t["r"], t["s"])
    if t["fam"] == "F14":
        return (t["pa"], t["op"])
    return (t["pa"], t["op"], t["var"], t["L"])


def job_plant(args):
    fam, i = args
    rng = random.Random(f"{SEED}-plant-{fam}-{i}")
    ct, crib, t = plant(rng, fam, MSGS)
    ok = main_status(fam, ct, crib, t["mode"], true_setting(t))
    bt = brute_status(fam, ct, crib, t["mode"], true_setting(t))
    dis = 0
    for _ in range(20):                      # G2 on the plant: random settings and modes
        st, md = random_setting(rng, fam), rng.choice(MODES[fam])
        b = brute_status(fam, ct, crib, md, st)
        if b is not None and b != main_status(fam, ct, crib, md, st):
            dis += 1
    return {"fam": fam, "i": i, "mode": t["mode"], "main_true": bool(ok), "brute_true": bt, "g2_disagree": dis}


def job_random_g2(i):
    rng = random.Random(f"{SEED}-g2-{i}")
    ct = "".join(rng.choice(AZ) for _ in range(97))
    crib = {j: rng.choice(AZ) for j in POS}
    out = {"i": i, "checked": 0, "unknown": 0, "disagree": 0, "main_true": 0}
    for fam in ("F13", "F14", "F17"):
        for _ in range(100):
            st, md = random_setting(rng, fam), rng.choice(MODES[fam])
            b, mn = brute_status(fam, ct, crib, md, st), main_status(fam, ct, crib, md, st)
            if b is None:
                out["unknown"] += 1
                continue
            out["checked"] += 1
            out["main_true"] += bool(mn)
            out["disagree"] += (b != mn)
    return out


def job_random_g3(i):
    rng = random.Random(f"{SEED}-g3-{i}")
    ct = "".join(rng.choice(AZ) for _ in range(97))
    crib = {j: rng.choice(AZ) for j in POS}
    return X.all_counts(ct, crib)


def load_msgs():
    d = json.loads((ROOT / "k4kit/data/reference_messages.json").read_text())
    return d["calibration"] + d["r20_templates"]


MSGS = load_msgs()


def main():
    t0 = time.time()
    out_dir = HERE / "gate"
    out_dir.mkdir(exist_ok=True)
    with Pool(2) as pool:
        plants = pool.map(job_plant, [(f, i) for f in ("F13", "F14", "F17") for i in range(N_PLANT)])
        g2 = pool.map(job_random_g2, range(N_RAND_G2))
        g3 = pool.map(job_random_g3, range(N_RAND_G3))
    g1 = {f: {"plants": sum(p["fam"] == f for p in plants), "main_true": sum(p["main_true"] for p in plants if p["fam"] == f),
              "brute_true": sum(p["brute_true"] is True for p in plants if p["fam"] == f),
              "by_mode": {}} for f in ("F13", "F14", "F17")}
    for p in plants:
        bm = g1[p["fam"]]["by_mode"].setdefault(p["mode"], [0, 0])
        bm[0] += 1
        bm[1] += p["main_true"]
    g2s = {"plant_settings_disagree": sum(p["g2_disagree"] for p in plants),
           "plant_true_main_vs_brute_disagree": sum(1 for p in plants if p["brute_true"] is not None and p["brute_true"] != p["main_true"]),
           "random_checked": sum(x["checked"] for x in g2), "random_unknown": sum(x["unknown"] for x in g2),
           "random_disagree": sum(x["disagree"] for x in g2), "random_main_true": sum(x["main_true"] for x in g2)}
    go = all(g1[f]["main_true"] == g1[f]["plants"] == N_PLANT for f in g1) and g2s["plant_settings_disagree"] == 0 \
        and g2s["plant_true_main_vs_brute_disagree"] == 0 and g2s["random_disagree"] == 0 \
        and g2s["random_unknown"] <= 0.10 * (g2s["random_checked"] + g2s["random_unknown"])
    gate = {"schema": "r141-gate-v1", "seed": SEED, "verdict": "GO" if go else "NO-GO", "G1": g1, "G2": g2s,
            "G3_random_counts": g3, "plants": plants, "source_sha256": {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest()
                                                                          for f in ("exact141.py", "gate141.py")},
            "wall_seconds": round(time.time() - t0, 1)}
    (out_dir / "GATE.json").write_text(json.dumps(gate, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"verdict": gate["verdict"], "G1": {f: [g1[f]["main_true"], g1[f]["plants"], g1[f]["brute_true"]] for f in g1},
                      "G2": g2s, "wall": gate["wall_seconds"]}, indent=1))


if __name__ == "__main__":
    main()
