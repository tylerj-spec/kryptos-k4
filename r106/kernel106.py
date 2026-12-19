"""Primary NumPy joint-state kernel; no target input and no outer solver."""
from dataclasses import dataclass
import hashlib
import math
from pathlib import Path

import numpy as np

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
MODEL_SHA256 = "d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43"


def load_model(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != MODEL_SHA256 or len(raw) != 4 * 26 ** 4:
        raise ValueError("primary model hash/shape mismatch")
    values = np.frombuffer(raw, dtype="<f4").astype(np.float64)
    if not np.isfinite(values).all():
        raise ValueError("nonfinite model")
    return np.rint(values * 10000).astype(np.int64)


def score(p, model):
    indexes = ((p[:-3] * 26 + p[1:-2]) * 26 + p[2:-1]) * 26 + p[3:]
    return int(model[indexes].sum(dtype=np.int64))


@dataclass
class Context:
    ct: str
    L: int
    s1: int
    s2: int
    cipher: np.ndarray
    matrix: np.ndarray
    constant: np.ndarray
    chain: np.ndarray
    parity: np.ndarray

    @classmethod
    def create(cls, ct, L, s1, s2):
        if len(ct) != 97 or any(ch not in AZ for ch in ct):
            raise ValueError("97 uppercase letters required")
        if type(L) is not int or not 1 <= L <= 5:
            raise ValueError("lag outside scope")
        if type(s1) is not int or type(s2) is not int or s1 not in (-1, 1) or s2 not in (-1, 1):
            raise ValueError("invalid signs")
        cipher = np.array([AZ.index(ch) for ch in ct], dtype=np.int64)
        matrix = np.zeros((97, 26), dtype=np.int64)
        constant = np.zeros(97, dtype=np.int64)
        sigma = -s1 * s2
        for i in range(L, 97):
            matrix[i] = sigma * matrix[i - L]
            matrix[i, cipher[i]] += 1
            constant[i] = sigma * constant[i - L] + 1
        indices = np.arange(97, dtype=np.int64)
        chain = indices % L
        parity = np.ones(97, dtype=np.int64)
        if sigma == -1:
            parity[(indices // L) % 2 == 1] = -1
        return cls(ct, L, s1, s2, cipher, matrix, constant, chain, parity)


@dataclass
class State:
    A: np.ndarray
    b: np.ndarray
    c: int
    starts: np.ndarray
    ranks: np.ndarray
    plaintext: np.ndarray
    primer: np.ndarray
    integer_score: int

    def clone(self):
        return State(self.A.copy(), self.b.copy(), self.c, self.starts.copy(),
                     self.ranks.copy(), self.plaintext.copy(), self.primer.copy(), self.integer_score)

    def record(self, context):
        inverse = np.argsort(self.b)
        return {"A": "".join(AZ[int(v)] for v in self.A),
                "B": "".join(AZ[int(v)] for v in inverse),
                "b": [int(v) for v in self.b], "c": self.c,
                "starts": [int(v) for v in self.starts],
                "primer": [int(v) for v in self.primer],
                "ranks": [int(v) for v in self.ranks],
                "plaintext": "".join(AZ[int(v)] for v in self.plaintext),
                "integer_score": self.integer_score,
                "L": context.L, "s1": context.s1, "s2": context.s2,
                "nomination": "DEVELOPMENT_ONLY_NOT_NOMINATED"}


def make_state(context, A, b, c, starts, model):
    if len(A) != 26 or sorted(A) != list(AZ):
        raise ValueError("invalid A")
    if len(b) != 26 or sorted(b) != list(range(26)):
        raise ValueError("invalid inverse B")
    if type(c) is not int or not 0 <= c < 26:
        raise ValueError("invalid constant")
    if len(starts) != context.L or any(type(x) is not int or not 0 <= x < 26 for x in starts):
        raise ValueError("invalid starts")
    a_array = np.array([AZ.index(ch) for ch in A], dtype=np.int64)
    b_array = np.array(b, dtype=np.int64)
    start_array = np.array(starts, dtype=np.int64)
    ranks = (context.parity * start_array[context.chain]
             + context.s1 * (context.matrix @ b_array)
             - context.s1 * c * context.constant) % 26
    plaintext = a_array[ranks]
    primer = (b_array[context.cipher[:context.L]] - context.s1 * ranks[:context.L]) % 26
    return State(a_array, b_array, c, start_array, ranks, plaintext, primer, score(plaintext, model))


def propose(context, state, kind, u, v, model):
    """kind 0/1: swap u,v; kind 2: add v to c; kind 3: add v to start u."""
    if kind not in (0, 1, 2, 3):
        raise ValueError("invalid proposal type")
    A, b, starts = state.A.copy(), state.b.copy(), state.starts.copy()
    c = state.c
    if kind == 0:
        if not (0 <= u < 26 and 0 <= v < 26 and u != v):
            raise ValueError("invalid A swap")
        A[u], A[v] = A[v], A[u]
        ranks = state.ranks.copy()
    elif kind == 1:
        if not (0 <= u < 26 and 0 <= v < 26 and u != v):
            raise ValueError("invalid B swap")
        delta = context.s1 * int(b[v] - b[u]) * (context.matrix[:, u] - context.matrix[:, v])
        b[u], b[v] = b[v], b[u]
        ranks = (state.ranks + delta) % 26
    elif kind == 2:
        if not 1 <= v <= 25:
            raise ValueError("invalid constant change")
        c = (c + v) % 26
        ranks = (state.ranks - context.s1 * v * context.constant) % 26
    else:
        if not (0 <= u < context.L and 1 <= v <= 25):
            raise ValueError("invalid chain-start change")
        starts[u] = (starts[u] + v) % 26
        ranks = (state.ranks + np.where(context.chain == u, context.parity * v, 0)) % 26
    plaintext = A[ranks]
    primer = (b[context.cipher[:context.L]] - context.s1 * ranks[:context.L]) % 26
    return State(A, b, c, starts, ranks, plaintext, primer, score(plaintext, model))


def accepted(old_score, new_score, word):
    u = (word + 0.5) / (2 ** 32)
    return new_score >= old_score or math.log(u) < (new_score - old_score) / (10000 * 3.5)
