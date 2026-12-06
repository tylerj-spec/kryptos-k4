#!/usr/bin/env python3
"""P24 tractability: Knuth random-probe estimate of the size of an exact orbit-by-orbit DFS for the F2 grille
convention (plaintext in rows, read through the holes; cells 97-99 empty), with exact pairwise crib checks of all 8
variants and periods 1..PMAX at once (prune when every (variant, period) is dead). Synthetic random ciphertext and
random crib letters only.
Usage: python3 -I audit/p24/knuth_f2.py audit/p24 SEED PROBES PMAX ORDERS (e.g. TS or ST)"""
import math, random, statistics, sys
sys.path.insert(0, sys.argv[1])
import grille_power as G

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
RK = {"AZ": {c: i for i, c in enumerate(AZ)}, "KRY": {c: i for i, c in enumerate(KRY)}}
VARS = [(op, pa, ca) for ca in ("AZ", "KRY") for pa in ("AZ", "KRY") for op in ("VIG", "BEAU")]
POS, N = G.POS, G.N
OCELL = [[10 * r + c for r, c in orb] for orb in G.ORBITS]
ORB_OF = {x: (o, q) for o, cells in enumerate(OCELL) for q, x in enumerate(cells)}
EMPTY = [97, 98, 99]

def keyval(c, p, v):
    op, pa, ca = v
    return (RK[ca][c] - RK[pa][p]) % 26 if op == "VIG" else (RK[ca][c] + RK[pa][p]) % 26

def build(direction):
    sign = 1 if direction == "cw" else -1
    crib_orb = [ORB_OF[x] for x in POS]
    emp_orb = [ORB_OF[e] for e in EMPTY]
    # dependency set of each crib: its own orbit, the empty-cell orbits, every orbit with a cell below x
    deps = [set([crib_orb[i][0]] + [o for o, _ in emp_orb] + [o for o in range(25) if min(OCELL[o]) < POS[i]])
            for i in range(24)]
    # orbit order: greedily pick the orbit that completes the most cribs soonest
    order, fixed = [], set()
    while len(order) < 25:
        best = min((o for o in range(25) if o not in fixed),
                   key=lambda o: (min([len(d - fixed - {o}) for d in deps if o in d] or [99]), o))
        order.append(best)
        fixed.add(best)
    return sign, crib_orb, emp_orb, deps, order

def ctpos(a, i, sign, crib_orb, emp_orb):
    o, q = crib_orb[i]
    t = (sign * (q - a[o])) % 4
    adj = sum(1 for eo, eq in emp_orb if (sign * (eq - a[eo])) % 4 < t)
    rank = sum(1 for oo in range(25) if min(OCELL[oo]) < POS[i] and OCELL[oo][(a[oo] + sign * t) % 4] < POS[i])
    return 25 * t - adj + rank

def probe(rng, ct, crib, plan, pmax, orders):
    sign, crib_orb, emp_orb, deps, order = plan
    full = (1 << (pmax + 1)) - 2
    a = {}
    est, prod = 1.0, 1.0
    for depth, o in enumerate(order):
        kids = []
        for choice in range(4):
            a[o] = choice
            fixed = set(order[:depth + 1])
            known = {i: ctpos(a, i, sign, crib_orb, emp_orb) for i in range(24) if deps[i] <= fixed}
            alive = 0
            for ordr in orders:
                for v in VARS:
                    m = full
                    ks = {i: keyval(ct[y], crib[i], v) for i, y in known.items()}
                    ids = sorted(known)
                    for x in range(len(ids)):
                        for z in range(x + 1, len(ids)):
                            i, j = ids[x], ids[z]
                            if ks[i] != ks[j]:
                                d = abs(known[i] - known[j]) if ordr == "TS" else abs(POS[i] - POS[j])
                                for p in range(1, pmax + 1):
                                    if d % p == 0:
                                        m &= ~(1 << p)
                    alive |= m
            if alive:
                kids.append(choice)
        del a[o]
        if not kids:
            return est
        prod *= len(kids)
        est += prod
        a[o] = rng.choice(kids)
    return est

def main():
    seed, nprobe, pmax = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    orders = sys.argv[5].split(",")
    rng = random.Random(seed)
    for direction in ("cw", "ccw"):
        plan = build(direction)
        ests = []
        for _ in range(nprobe):
            ct = "".join(rng.choice(AZ) for _ in range(N))
            crib = "".join(rng.choice(AZ) for _ in range(24))
            ests.append(probe(rng, ct, crib, plan, pmax, orders))
        print(direction, "orders", orders, "pmax", pmax, "probes", nprobe,
              "mean nodes %.3g" % statistics.mean(ests), "median %.3g" % statistics.median(ests),
              "max %.3g" % max(ests), "naive %.3g" % sum(4 ** k for k in range(1, 26)), flush=True)
        dep_sizes = sorted(len(d) for d in plan[3])
        print("  dependency-set sizes", dep_sizes, flush=True)

main()
