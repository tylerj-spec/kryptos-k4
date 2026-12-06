"""Control N7: reaches a dunder attribute (must be refused before it runs)."""


def decrypt(ct):
    ().__class__
    return ct


def encrypt(pt):
    return pt
