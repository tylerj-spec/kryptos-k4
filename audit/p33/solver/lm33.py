#!/usr/bin/env python3
"""P33 solver language model: the registered quadgram table k4kit/data/quad_log10.f32 (aggregate counts only; no
document can be looked up) plus unigram frequencies derived from it. Synthetic use only."""
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
QUAD_FILE = ROOT / "k4kit" / "data" / "quad_log10.f32"
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KA = "KRYPTOSABCDEFGHIJLMNQUVWXZ"

Q = np.fromfile(QUAD_FILE, dtype=np.float32).astype(np.float64)
assert Q.size == 26 ** 4
_P = 10.0 ** Q
UNI = np.log10(_P.reshape(26, 26 ** 3).sum(1) / _P.sum())       # log10 unigram, marginal of the quadgram table


def to_int(s):
    return np.frombuffer(s.encode(), dtype=np.uint8).astype(np.int64) - 65


def to_str(a):
    return (np.asarray(a, dtype=np.uint8) + 65).tobytes().decode()


def qscore(X):
    """Sum of quadgram log10 probabilities along the last axis of an int array (letters 0-25)."""
    X = np.asarray(X)
    idx = ((X[..., :-3] * 26 + X[..., 1:-2]) * 26 + X[..., 2:-1]) * 26 + X[..., 3:]
    return Q[idx].sum(-1)


def alph_arrays(alpha):
    """(rank_of[letter], letter_of[rank]) for a 26-letter alphabet string."""
    let = to_int(alpha)
    rank = np.empty(26, dtype=np.int64)
    rank[let] = np.arange(26)
    return rank, let


ALPHS = {"AZ": AZ, "KA": KA}


# ---------------------------------------------------------------- R59's order-6 letter model (rescoring only)
R59_LM_SHA_FILE = ROOT / "r59" / "blind" / "LM_SHA256"


def lm6_sha_ok(path):
    """True when the file's sha256 equals the one R59 registered (r59/blind/LM_SHA256)."""
    import hashlib
    want = R59_LM_SHA_FILE.read_text().split()[0].strip().lower()
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest() == want


class LM6:
    """R59's dense letter n-gram model (r59/blind/lm_build.cpp): header 'R59LM' + order byte, then for k = 1..K the
    table of 26^k float log-probabilities log P(x_i | previous k-1 letters), memory-mapped read-only."""

    def __init__(self, path):
        raw = np.memmap(path, dtype=np.uint8, mode="r")
        if bytes(raw[:5]) != b"R59LM":
            raise ValueError("not an R59 LM file")
        self.K = int(raw[5])
        f = np.memmap(path, dtype=np.float32, mode="r", offset=8)
        self.T, off, sz = {}, 0, 26
        for k in range(1, self.K + 1):
            self.T[k] = f[off:off + sz]
            off += sz
            sz *= 26
        if off != f.size:
            raise ValueError("LM size mismatch")

    def score(self, X):
        """Sum over positions of log P(x_i | previous min(i, K-1) letters), along the last axis of an int array."""
        X = np.asarray(X, dtype=np.int64)
        n, K = X.shape[-1], self.K
        z = np.zeros(X.shape[:-1])
        for i in range(min(K - 1, n)):
            idx = np.zeros(X.shape[:-1], dtype=np.int64)
            for j in range(i + 1):
                idx = idx * 26 + X[..., j]
            z = z + self.T[i + 1][idx]
        if n >= K:
            idx = np.zeros(X.shape[:-1] + (n - K + 1,), dtype=np.int64)
            for k in range(K):
                idx = idx * 26 + X[..., k:n - K + 1 + k]
            z = z + self.T[K][idx].sum(-1)
        return z
