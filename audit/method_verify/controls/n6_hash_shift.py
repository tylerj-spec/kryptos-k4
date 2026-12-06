"""Control N6: shifts each position by hash(str(i)) % 26, which differs between processes."""
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def decrypt(ct):
    return "".join(AZ[(AZ.index(c) - hash(str(i))) % 26] for i, c in enumerate(ct))


def encrypt(pt):
    return "".join(AZ[(AZ.index(p) + hash(str(i))) % 26] for i, p in enumerate(pt))
