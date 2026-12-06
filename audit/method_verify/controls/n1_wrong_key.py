"""Control N1: K1's method with the wrong key (K2's ABSCISSA)."""
KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
KEY = "ABSCISSA"


def decrypt(ct):
    return "".join(KRY[(KRY.index(c) - KRY.index(KEY[i % len(KEY)])) % 26] for i, c in enumerate(ct))


def encrypt(pt):
    return "".join(KRY[(KRY.index(p) + KRY.index(KEY[i % len(KEY)])) % 26] for i, p in enumerate(pt))
