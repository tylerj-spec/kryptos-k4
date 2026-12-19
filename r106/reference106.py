"""Literal R106 reference: no imports from the optimized implementation.

Pure Python cipher equations, complete witnesses, and scalar integer scoring.
The public engineering fixtures are not recovery or target evidence.
"""
import hashlib
import math
import struct
from pathlib import Path

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
MODEL_SHA256 = "d2a64e70154725a0c0d1901690df47c73086e0bfc112ad419aad2eb069f89a43"


def alphabet(value):
    if not isinstance(value, str) or len(value) != 26 or sorted(value) != list(AZ):
        raise ValueError("alphabet must be a permutation of A-Z")
    return value


def parameters(text, A, B, L, s1, s2, c, primer=None):
    alphabet(A)
    alphabet(B)
    if not isinstance(text, str) or len(text) != 97 or any(ch not in AZ for ch in text):
        raise ValueError("exactly 97 A-Z symbols required")
    if type(L) is not int or not 1 <= L <= 5:
        raise ValueError("lag outside registered scope")
    if type(s1) is not int or type(s2) is not int or s1 not in (-1, 1) or s2 not in (-1, 1):
        raise ValueError("sign outside registered scope")
    if type(c) is not int or not 0 <= c < 26:
        raise ValueError("constant outside registered scope")
    if primer is not None:
        if len(primer) != L or any(type(v) is not int or not 0 <= v < 26 for v in primer):
            raise ValueError("malformed primer")


def encrypt(pt, A, B, L, s1, s2, c, primer):
    parameters(pt, A, B, L, s1, s2, c, primer)
    ranks = {ch: i for i, ch in enumerate(A)}
    out = []
    for i, ch in enumerate(pt):
        term = primer[i] if i < L else s2 * ranks[pt[i - L]] + c
        out.append(B[(s1 * ranks[ch] + term) % 26])
    return "".join(out)


def decrypt(ct, A, B, L, s1, s2, c, primer):
    parameters(ct, A, B, L, s1, s2, c, primer)
    cipher_ranks = {ch: i for i, ch in enumerate(B)}
    plain_ranks = {ch: i for i, ch in enumerate(A)}
    out, ranks = [], []
    for i, ch in enumerate(ct):
        term = primer[i] if i < L else s2 * plain_ranks[out[i - L]] + c
        x = (s1 * (cipher_ranks[ch] - term)) % 26
        ranks.append(x)
        out.append(A[x])
    return "".join(out), ranks


def from_starts(ct, A, b, L, s1, s2, c, starts):
    if len(b) != 26 or sorted(b) != list(range(26)):
        raise ValueError("inverse B is not a permutation")
    if len(starts) != L or any(type(v) is not int or not 0 <= v < 26 for v in starts):
        raise ValueError("malformed chain starts")
    B = "".join(AZ[b.index(rank)] for rank in range(26))
    parameters(ct, A, B, L, s1, s2, c)
    x = []
    for i, ch in enumerate(ct):
        if i < L:
            x.append(starts[i])
        else:
            x.append((s1 * (b[AZ.index(ch)] - s2 * x[i - L] - c)) % 26)
    pt = "".join(A[v] for v in x)
    primer = [(b[AZ.index(ct[i])] - s1 * x[i]) % 26 for i in range(L)]
    return {"plaintext": pt, "ranks": x, "primer": primer, "B": B}


def load_scores(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != MODEL_SHA256 or len(raw) != 4 * 26 ** 4:
        raise ValueError("reference model hash/shape mismatch")
    floats = struct.unpack("<" + "f" * (26 ** 4), raw)
    if any(not math.isfinite(v) for v in floats):
        raise ValueError("nonfinite model score")
    return [round(float(v) * 10000) for v in floats]


def score(pt, scores):
    if len(pt) != 97 or any(ch not in AZ for ch in pt):
        raise ValueError("score requires 97 uppercase letters")
    total = 0
    for i in range(94):
        index = 0
        for ch in pt[i:i + 4]:
            index = 26 * index + AZ.index(ch)
        total += scores[index]
    return total


def accept(old_score, new_score, word):
    if type(word) is not int or not 0 <= word < 2 ** 32:
        raise ValueError("invalid acceptance word")
    if new_score >= old_score:
        return True
    u = (word + 0.5) / 4294967296.0
    return math.log(u) < (new_score - old_score) / 35000.0


def witness(ct, record, scores=None):
    A, B = record["A"], record["B"]
    L, s1, s2, c = record["L"], record["s1"], record["s2"], record["c"]
    primer, starts, pt = record["primer"], record["starts"], record["plaintext"]
    back = encrypt(pt, A, B, L, s1, s2, c, primer)
    again, ranks = decrypt(ct, A, B, L, s1, s2, c, primer)
    if back != ct or again != pt or ranks[:L] != starts:
        raise AssertionError("complete forward/inverse witness mismatch")
    b = [B.index(ch) for ch in AZ]
    if record.get("b", b) != b:
        raise AssertionError("inverse-B serialization mismatch")
    if record.get("ranks", ranks) != ranks:
        raise AssertionError("rank serialization mismatch")
    if scores is not None and score(pt, scores) != record["integer_score"]:
        raise AssertionError("retained scalar score mismatch")
    return {"forward_ciphertext": back, "inverse_plaintext": again,
            "positions": 97, "valid": True}
