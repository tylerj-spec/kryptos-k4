#!/usr/bin/env python3
"""R133 primary: reduce two ciphertexts enciphered with the SAME per-position key (a "depth") to R59 running-key inputs.

Model. For plaintext letter p, key letter k, plain alphabet P, cipher alphabet C, key numbering K (each AZ or KRY), ranks
taken in the alphabet:  VIG c = C[P(p) + K(k)],  VARB c = C[P(p) - K(k)],  BEAU c = C[K(k) - P(p)]   (mod 26).
If K4 and K5 share the key letter at every position i (same convention), then with d_i = C^-1(c4_i) - C^-1(c5_i):
    VIG, VARB:  d_i = P(p4_i) - P(p5_i)        BEAU:  d_i = P(p5_i) - P(p4_i)
The key and K cancel. Writing d as letters X[d_i] with X = P turns the pair into one R59 running-key problem under the
convention X_VARB (c = X[x(p) - x(k)]): the solver's "plaintext" A and "key" B satisfy A - B = d, with (A, B) = (p4, p5)
for VIG/VARB and (p5, p4) for BEAU. Four inputs per pair: C in {AZ, KRY} x X in {AZ, KRY}.
"""
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
ALPH = {"AZ": AZ, "KRY": KRY}
OPS = ("VIG", "VARB", "BEAU")


def conventions():
    """The 24 conventions as (op, P, C, K) alphabet names."""
    return [(op, p, c, k) for op in OPS for p in ALPH for c in ALPH for k in ALPH]


def conv_name(cv):
    return "_".join(cv)


def encipher(pt, key, cv):
    op, P, C, K = (cv[0],) + tuple(ALPH[x] for x in cv[1:])
    out = []
    for a, b in zip(pt, key, strict=True):
        x, y = P.index(a), K.index(b)
        z = x + y if op == "VIG" else x - y if op == "VARB" else y - x
        out.append(C[z % 26])
    return "".join(out)


def d_stream(c4, c5, cname):
    C = ALPH[cname]
    return [(C.index(a) - C.index(b)) % 26 for a, b in zip(c4, c5, strict=True)]


def depth_inputs(c4, c5):
    """The four R59 inputs of a pair: list of (label, C name, X name, letters, solver convention)."""
    if len(c4) != len(c5):
        raise ValueError("unequal lengths")
    out = []
    for cname in ALPH:
        d = d_stream(c4, c5, cname)
        for xname, X in ALPH.items():
            out.append((f"C{cname}_X{xname}", cname, xname, "".join(X[v] for v in d), f"{xname}_VARB"))
    return out


def texts_for(A, B, op):
    """Map a solver output (A, B) to (p4, p5) under the operation."""
    return (B, A) if op == "BEAU" else (A, B)


def witness(letters, xname, A, B):
    """True iff A - B reproduces the input letters in X ranks (the solver's own re-encryption, recomputed here)."""
    X = ALPH[xname]
    return len(A) == len(B) == len(letters) and all(
        X[(X.index(a) - X.index(b)) % 26] == c for a, b, c in zip(A, B, letters))


def predicted_pairs(c4l, c5l, cname, xname, orient):
    """Primary prediction of the (x, y) letter pairs consistent at one position: X ranks with x - y = d (orient +1) or
    y - x = d (orient -1)."""
    C, X = ALPH[cname], ALPH[xname]
    d = (C.index(c4l) - C.index(c5l)) % 26
    return {(a, b) for a in AZ for b in AZ if (orient * (X.index(a) - X.index(b))) % 26 == d}
