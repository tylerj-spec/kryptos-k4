"""Control N8: uses str.format (must be refused before it runs)."""


def decrypt(ct):
    return "{}".format(ct)


def encrypt(pt):
    return pt
