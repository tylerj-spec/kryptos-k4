"""Control P1: K1, Vigenere on the KRYPTOS tableau with key PALIMPSEST."""
KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
KEY = "PALIMPSEST"


def decrypt(ct):
    return "".join(KRY[(KRY.index(c) - KRY.index(KEY[i % len(KEY)])) % 26] for i, c in enumerate(ct))


def encrypt(pt):
    return "".join(KRY[(KRY.index(p) + KRY.index(KEY[i % len(KEY)])) % 26] for i, p in enumerate(pt))
