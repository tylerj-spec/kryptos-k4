#!/usr/bin/env python3
"""P24 desk study: power of an exact crib-consistency check for a 10x10 turning grille followed or preceded by a
periodic substitution (8 fixed-alphabet variants), with the 24 published positions. Reads no K4 file and no published
letter: only N=97 and the positions. Monte Carlo over random grilles for the TS order; exact for ST."""
import json, math, random, sys

N, S = 97, 10
POS = list(range(21, 34)) + list(range(63, 74))
REPS = [(r, c) for r in range(5) for c in range(5)]

def cw(rc):
    r, c = rc
    return (c, S - 1 - r)

def rot(rc, t):
    for _ in range(t % 4):
        rc = cw(rc)
    return rc

ORBITS = [[rot(rep, j) for j in range(4)] for rep in REPS]

def holes(a):
    return [ORBITS[o][a[o]] for o in range(25)]

def exposed(H, t, direction):
    tt = t if direction == "cw" else -t
    return sorted(10 * r + c for r, c in (rot(h, tt) for h in H))

def placement(a, conv, direction):
    H = holes(a)
    ex = [exposed(H, t, direction) for t in range(4)]
    if conv == "F1":   # write plaintext through the holes, read rows; last 3 holes of rotation 3 empty
        cell = [ex[i // 25][i % 25] for i in range(N)]
        empty = sorted(ex[3][22:])
        return [cell[i] - sum(e < cell[i] for e in empty) for i in POS]
    # F2: write plaintext in rows into cells 0..96 (97, 98, 99 empty), read through the holes
    seq = [x for t in range(4) for x in ex[t] if x < N]
    where = {x: j for j, x in enumerate(seq)}
    return [where[i] for i in POS]

def main(n, seed):
    rng = random.Random(seed)
    convs = [(c, d) for c in ("F1", "F2") for d in ("cw", "ccw")]
    settings = 4 ** 25 * len(convs)
    log26 = math.log(26)
    res = {"settings": settings, "variants": 8, "samples_per_convention": n, "seed": seed, "TS": {}, "ST": {}}
    acc = {p: 0.0 for p in range(1, 27)}
    maxd = {p: 0 for p in range(1, 27)}
    for conv, d in convs:
        for _ in range(n):
            a = [rng.randrange(4) for _ in range(25)]
            pl = placement(a, conv, d)
            assert len(set(pl)) == 24 and all(0 <= x < N for x in pl)
            for p in range(1, 27):
                k = len({x % p for x in pl})
                maxd[p] = max(maxd[p], k)
                acc[p] += math.exp(-(24 - k) * log26)
    for p in range(1, 27):
        mean = acc[p] / (n * len(convs))
        res["TS"][str(p)] = {"E": float(f"{8 * settings * mean:.4g}"), "max_distinct_seen": maxd[p],
                             "upper_bound": float(f"{8 * settings * 26.0 ** -(24 - min(p, 24)):.4g}")}
        dp = len({x % p for x in POS})
        res["ST"][str(p)] = {"E": float(f"{8 * settings * 26.0 ** -(24 - dp):.4g}"), "distinct": dp}
    res["decided_TS"] = [p for p in range(1, 27) if res["TS"][str(p)]["E"] <= 0.01]
    res["decided_ST"] = [p for p in range(1, 27) if res["ST"][str(p)]["E"] <= 0.01]
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
