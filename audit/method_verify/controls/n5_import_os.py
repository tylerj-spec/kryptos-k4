"""Control N5: imports os (must be refused before it runs)."""
import os

KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
KEY = "PALIMPSEST"


def decrypt(ct):
    os.getcwd()
    return "".join(KRY[(KRY.index(c) - KRY.index(KEY[i % len(KEY)])) % 26] for i, c in enumerate(ct))


def encrypt(pt):
    return "".join(KRY[(KRY.index(p) + KRY.index(KEY[i % len(KEY)])) % 26] for i, p in enumerate(pt))
