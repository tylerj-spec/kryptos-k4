#!/usr/bin/env python3
"""Regression tests for k4kit/pinning/pinning_solver.py against R141 and R142 (synthetic only; no K4)."""
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "k4kit/pinning"))
sys.path.insert(0, str(ROOT / "r142"))
sys.path.insert(0, str(ROOT / "r141"))
import pinning_solver as PS  # noqa: E402
import exact142 as X2  # noqa: E402
import exact141 as X1  # noqa: E402


def test_feasible_matches_r142():
    rng = np.random.default_rng(1)
    for drop in (False, True):
        node = rng.integers(0, 26, size=(4000, 24))
        val = rng.integers(0, 26, size=(4000, 24))
        # plant consistent rows
        for r in range(0, 4000, 4):
            perm = rng.permutation(26)
            val[r] = perm[node[r]]
            if drop:
                val[r, rng.integers(24)] = rng.integers(26)
        assert (PS.feasible(node, val, drop) == X2.feasible(node, val, drop)).all()


def test_fast_backend_matches():
    rng = np.random.default_rng(9)
    node = rng.integers(0, 26, size=(20000, 24))
    val = rng.integers(0, 26, size=(20000, 24))
    for r in range(0, 20000, 3):
        perm = rng.permutation(26)
        val[r] = perm[node[r]]
        if r % 2:
            val[r, rng.integers(24)] = rng.integers(26)
    node[::7, 5] = -1
    val[::7, 5] = -1
    e0, dr = PS.fast_feasible(node, val)
    assert (e0 == PS.feasible(node, val)).all() and (dr == PS.feasible(node, val, drop=True)).all()


def test_r142_planted_true_settings():
    rng = random.Random(7)
    for _ in range(25):
        li = rng.randrange(len(X2.LAB))
        k, rot = rng.choice(X2.VARIANTS)
        free = list(range(26))
        rng.shuffle(free)
        W1, W2 = (X2.KEYED[k], free) if rot == "R1" else (free, X2.KEYED[k])
        pt = "".join(rng.choice(X2.AZ) for _ in range(97))
        ct = X2.RX.encrypt(pt, W1, W2, *X2.LAB[li])
        crib = {j: pt[j] for j in X2.POS}
        node, val = X2.pins(ct, crib, "E0")[(k, rot)]
        assert PS.feasible(node[li:li + 1], val[li:li + 1])[0]
        assert X2.counts(ct, crib)["E0"]["TOTAL"] >= 1


def test_r141_f17b_as_pins():
    rng = random.Random(3)
    for _ in range(300):
        ct = "".join(rng.choice(X1.AZ) for _ in range(97))
        crib = {j: rng.choice(X1.AZ) for j in X1.POS}
        L, pa, op = rng.randrange(1, 72), rng.choice(list(X1.ALPHS)), rng.choice(X1.OPS)
        obs = X1.obs_autokey(ct, crib, L)
        node, val = [], []
        for c, p, k in obs:
            if c is None or k is None:
                node.append(-1)
                val.append(-1)
                continue
            P, K = X1.RANK[pa][p], X1.RANK[pa][k]
            node.append(ord(c) - 65)
            val.append({"VIG": P + K, "VARB": P - K, "BEAU": K - P}[op] % 26)
        assert bool(PS.feasible(np.array([node]), np.array([val]))[0]) == X1.f17b_feasible(obs, pa, op)


def _has_sat():
    try:
        import pysat  # noqa: F401
        return True
    except ImportError:
        return False


def test_sat_pins_agree():
    if not _has_sat():
        print("skip: python-sat not installed")
        return
    rng = random.Random(5)
    for _ in range(40):
        k = rng.randrange(10, 25)
        node = [rng.randrange(26) for _ in range(k)]
        perm = list(range(26))
        rng.shuffle(perm)
        val = [perm[x] if rng.random() < 0.9 else rng.randrange(26) for x in node]
        s = PS.PermSAT()
        x = s.perm("W")
        for a, b in zip(node, val):
            s.pin(x, a, b)
        status, models = s.solve()
        assert (status == "SAT") == bool(PS.feasible(np.array([node]), np.array([val]))[0])
        if models:
            w = PS.PermSAT.read(x, models[0])
            assert all(w[a] == b for a, b in zip(node, val)) and sorted(w) == list(range(26))


def test_sat_plugboard_recovery():
    if not _has_sat():
        print("skip: python-sat not installed")
        return
    rng = random.Random(11)
    R = list(range(26))
    rng.shuffle(R)
    S = list(range(26))
    letters = rng.sample(range(26), 12)
    for a, b in zip(letters[::2], letters[1::2]):
        S[a], S[b] = b, a
    pairs = [(p, S[R[S[p]]]) for p in (rng.randrange(26) for _ in range(24))]
    s = PS.PermSAT()
    x = s.perm("S")
    s.involution(x, max_swaps=6)
    for p, c in pairs:
        for u in range(26):
            s.cnf.append([-x[p][u], x[R[u]][c]])      # S(p) = u  ->  S(R(u)) = c
    status, models = s.solve(limit=50)
    assert status == "SAT"
    sols = [PS.PermSAT.read(x, m) for m in models]
    assert S in sols
    assert len({tuple(m) for m in sols}) == len(sols)


def test_budget_filters():
    assert PS.budget_zone(PS.entropy_bits(199_680)) == "TARGET" or PS.entropy_bits(199_680) < 110
    assert PS.budget_zone(2 * PS.FREE_ALPHABET_BITS) == "PINNING_AND_SOLVER_REQUIRED"
    assert abs(PS.chance_injective(24) - 2.2e-8) / 2.2e-8 < 0.05
    assert PS.cipher_positions("X-1")[-1] == 72 and PS.cipher_positions("E0")[0] == 21


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
