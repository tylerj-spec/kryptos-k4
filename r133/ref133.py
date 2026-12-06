#!/usr/bin/env python3
"""R133 reference: brute force over key letters, independent of depth133's algebra.

A pair of plaintext letters (x, y) is consistent at a position under a convention iff SOME key letter k gives
enc(x, k) = c4 and enc(y, k) = c5. The encipherment is written out from the tableau definition, separately from
depth133.encipher."""
_AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
_KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
_A = {"AZ": _AZ, "KRY": _KRY}


def _rank(alph, ch):
    for i, a in enumerate(alph):
        if a == ch:
            return i
    raise ValueError(ch)


def enc_letter(p, k, op, P, C, K):
    P, C, K = _A[P], _A[C], _A[K]
    if op == "VIG":
        return C[(_rank(P, p) + _rank(K, k)) % 26]
    if op == "VARB":
        return C[(_rank(P, p) - _rank(K, k)) % 26]
    if op == "BEAU":
        return C[(_rank(K, k) - _rank(P, p)) % 26]
    raise ValueError(op)


def consistent_pairs(c4l, c5l, op, P, C, K):
    out = set()
    for k in _AZ:
        xs = [x for x in _AZ if enc_letter(x, k, op, P, C, K) == c4l]
        ys = [y for y in _AZ if enc_letter(y, k, op, P, C, K) == c5l]
        out.update((x, y) for x in xs for y in ys)
    return out
