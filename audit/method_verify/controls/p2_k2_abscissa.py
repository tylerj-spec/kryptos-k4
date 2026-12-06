"""Controls P2 and P2b: K2, Vigenere on the KRYPTOS tableau with key ABSCISSA."""
KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
KEY = "ABSCISSA"


def decrypt(ct):
    return "".join(KRY[(KRY.index(c) - KRY.index(KEY[i % len(KEY)])) % 26] for i, c in enumerate(ct))


def encrypt(pt):
    return "".join(KRY[(KRY.index(p) + KRY.index(KEY[i % len(KEY)])) % 26] for i, p in enumerate(pt))
