#!/usr/bin/env python3
"""Reusable pinning framework for type B exact checks (Tyler, 20 Dec 2026; audit/PINNING_PROCEDURE.md).

A family is declared by a pin function: for a ciphertext, the published letters and an error mode, it returns, per
variant, two integer arrays of shape (settings, k): the free parameter's addressed entry ("node") and the value the
cipher forces there ("val"), with -1 for a position that pins nothing (for example an autokey seed). A setting is
feasible iff its pins are consistent (same node, same value) and injective (different nodes, different values).

Pinning invariant: the free parameter's evolution must be driven by the structured half or by position, never by the
free parameter's own output. A family that breaks it is not a pin family (R140 territory).

Also here: error-mode helpers, the entropy budget filter, the chance-rate estimate, and a SAT backend (python-sat) for
combinatorial free parameters such as a restricted plugboard. Counts only; nothing here decodes a ciphertext."""
from math import factorial, log2

import numpy as np

POS = list(range(21, 34)) + list(range(63, 74))
RUN_B = set(range(63, 74))
SLIP_MODES = {"X-1": -1, "X+1": 1, "X-2": -2, "X+2": 2}


# ------------------------------------------------------------------ error modes
def cipher_positions(mode, pos=POS):
    """Carved ciphertext index for each published position under a slip mode (state stays with the original index)."""
    d = SLIP_MODES.get(mode, 0)
    return [j + d if j in RUN_B else j for j in pos]


# ------------------------------------------------------------------ feasibility of pins
def feasible(node, val, drop=False):
    """node, val: int arrays (S, k); -1 marks no pin. Returns bool (S,): consistent and injective
    (with drop=True: after setting aside at most one pin)."""
    node, val = np.asarray(node), np.asarray(val)
    k = node.shape[1]
    a, b = np.triu_indices(k, 1)
    live = (node[:, a] >= 0) & (node[:, b] >= 0)
    bad = live & ((node[:, a] == node[:, b]) != (val[:, a] == val[:, b]))
    nb = bad.sum(1)
    if not drop:
        return nb == 0
    si, pi = np.nonzero(bad)
    cnt = np.zeros(node.shape, dtype=np.int64)
    np.add.at(cnt, (si, a[pi]), 1)
    np.add.at(cnt, (si, b[pi]), 1)
    return (nb == 0) | (cnt.max(1) == nb)


def distinct_pins(node):
    """Distinct pinned entries per setting (S,)."""
    node = np.asarray(node)
    return np.array([len({x for x in row if x >= 0}) for row in node])


def completions(node, size=26):
    """Number of completions of an injective pin set into a full permutation: (size - distinct)! per setting."""
    return [factorial(size - d) for d in distinct_pins(node)]


# ------------------------------------------------------------------ budget filters (run before any readiness)
FREE_ALPHABET_BITS = log2(factorial(26))          # 88.4


def entropy_bits(structural_settings, free_bits=FREE_ALPHABET_BITS):
    """Effective free-key entropy of a family: structural labels plus the free parameter."""
    return log2(max(1, structural_settings)) + free_bits


def budget_zone(bits):
    """Tyler's 20 Dec budget: <=100 bits target zone; 100-180 needs pinning plus a real solver; >180 stop."""
    return "TARGET" if bits <= 100 else ("PINNING_AND_SOLVER_REQUIRED" if bits <= 180 else "STOP")


def chance_injective(distinct, size=26):
    """Probability that `distinct` uniformly random pins on distinct entries are injective."""
    return factorial(size) / factorial(size - distinct) / size ** distinct


def expected_chance(settings, distinct=24, size=26):
    return settings * chance_injective(distinct, size)


# ------------------------------------------------------------------ SAT backend (python-sat)
class PermSAT:
    """One-hot permutation variables x[i][j] (i -> j) with exactly-one rows and columns, plus helpers for
    pins, involutions with a bounded number of swaps (plugboards), and model enumeration."""

    def __init__(self, size=26):
        from pysat.formula import CNF, IDPool
        self.size, self.pool, self.cnf = size, IDPool(), CNF()
        self.perm_vars = []

    def perm(self, name):
        from pysat.card import CardEnc, EncType
        x = [[self.pool.id((name, i, j)) for j in range(self.size)] for i in range(self.size)]
        for i in range(self.size):
            for lits in (x[i], [x[r][i] for r in range(self.size)]):
                self.cnf.extend(CardEnc.equals(lits=lits, bound=1, vpool=self.pool, encoding=EncType.seqcounter).clauses)
        self.perm_vars += [v for row in x for v in row]
        return x

    def pin(self, x, i, j):
        self.cnf.append([x[i][j]])

    def involution(self, x, max_swaps=None):
        """x is its own inverse; at most max_swaps transpositions (2*max_swaps non-fixed points)."""
        from pysat.card import CardEnc, EncType
        for i in range(self.size):
            for j in range(self.size):
                self.cnf.append([-x[i][j], x[j][i]])
        if max_swaps is not None:
            moved = [-x[i][i] for i in range(self.size)]
            self.cnf.extend(CardEnc.atmost(lits=moved, bound=2 * max_swaps, vpool=self.pool,
                                           encoding=EncType.seqcounter).clauses)

    def solve(self, limit=1):
        """Returns (status, models): 'SAT' / 'UNSAT' and up to `limit` distinct assignments of the permutation
        variables (each a list of true permutation-variable ids). limit > 1 enumerates; blocking uses only the
        permutation variables, so auxiliary encodings never duplicate a model."""
        from pysat.solvers import Cadical153
        models, keep = [], set(self.perm_vars)
        with Cadical153(bootstrap_with=self.cnf.clauses) as s:
            while len(models) < limit and s.solve():
                on = [v for v in s.get_model() if v > 0 and v in keep]
                models.append(on)
                s.add_clause([-v for v in on])
        return ("SAT" if models else "UNSAT"), models

    @staticmethod
    def read(x, model):
        on = set(model)
        return [next(j for j in range(len(row)) if row[j] in on) for row in x]

# ------------------------------------------------------------------ fast C backend (same semantics as feasible)
_FAST = None


def _fast_lib():
    global _FAST
    if _FAST is None:
        import ctypes
        import subprocess
        import tempfile
        from pathlib import Path
        src = Path(__file__).resolve().parent / "pins.c"
        import hashlib
        so = Path(tempfile.gettempdir()) / f"k4pins_{hashlib.sha256(src.read_bytes()).hexdigest()[:16]}.so"
        if not so.exists():
            subprocess.run(["gcc", "-O3", "-shared", "-fPIC", str(src), "-o", str(so)], check=True)
        _FAST = ctypes.CDLL(str(so))
        P = np.ctypeslib.ndpointer
        _FAST.check.argtypes = [ctypes.c_long, ctypes.c_int, P(np.int32), P(np.int32), P(np.uint8), P(np.uint8)]
    return _FAST


def fast_feasible(node, val):
    """(e0, drop) boolean arrays (S,), identical in meaning to feasible(node, val) and feasible(node, val, drop=True)."""
    node = np.ascontiguousarray(node, dtype=np.int32)
    val = np.ascontiguousarray(val, dtype=np.int32)
    S, k = node.shape
    e0, dr = np.zeros(S, dtype=np.uint8), np.zeros(S, dtype=np.uint8)
    _fast_lib().check(S, k, node, val, e0, dr)
    return e0.astype(bool), dr.astype(bool)
