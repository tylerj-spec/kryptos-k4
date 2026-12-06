#!/usr/bin/env python3
"""R131 reference implementation (PREREGISTRATION section 4), written independently of amsco131.py: AMSCO enciphering
of each setting by filling cells and reading columns, the periodic substitution, and the crib check by building a
residue -> key map per period. Library module; reads nothing by itself."""
from itertools import islice, permutations

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
ALPH = {"AZ": AZ, "KRY": KRY}
N = 97
POS = list(range(21, 34)) + list(range(63, 74))
VARIANTS = [("VIG", "AZ", "AZ"), ("BEAU", "AZ", "AZ"), ("VIG", "KRY", "AZ"), ("BEAU", "KRY", "AZ"),
            ("VIG", "AZ", "KRY"), ("BEAU", "AZ", "KRY"), ("VIG", "KRY", "KRY"), ("BEAU", "KRY", "KRY")]


def grid_cells(n, w, first, rule):
    """List of cells (row, column, [plaintext indices]) in filling order."""
    cells, i, row = [], 0, 0
    while i < n:
        size = first if rule == "same" else (first if row % 2 == 0 else 3 - first)
        for col in range(w):
            if i >= n:
                break
            k = min(size, n - i)
            cells.append((row, col, list(range(i, i + k))))
            i += k
            size = 1 if size == 2 else 2
        row += 1
    return cells


def read_order(n, w, first, rule, sigma):
    """order[j] = plaintext index read out at ciphertext position j (forward)."""
    cells = grid_cells(n, w, first, rule)
    out = []
    for col in sigma:
        for row, c, idx in sorted(cells, key=lambda t: t[0]):
            if c == col:
                out.extend(idx)
    return out


def all_settings():
    for w in range(2, 10):
        for first in (1, 2):
            for rule in ("alternate", "same"):
                for direction in ("forward", "inverse"):
                    for sigma in permutations(range(w)):
                        yield (w, first, rule, direction, sigma)


def setting_by_id(sid):
    """Unrank a canonical setting id: blocks of w! orders per (w, first, rule, direction), lexicographic within."""
    from math import factorial
    for w in range(2, 10):
        n = factorial(w)
        for first in (1, 2):
            for rule in ("alternate", "same"):
                for direction in ("forward", "inverse"):
                    if sid < n:
                        return (w, first, rule, direction, next(islice(permutations(range(w)), sid, None)))
                    sid -= n
    raise IndexError("setting id out of range")


def transpose(text, s):
    w, first, rule, direction, sigma = s
    order = read_order(len(text), w, first, rule, sigma)
    if direction == "forward":
        return "".join(text[i] for i in order)
    out = [None] * len(text)
    for i, j in enumerate(order):
        out[j] = text[i]
    return "".join(out)


def untranspose(text, s):
    w, first, rule, direction, sigma = s
    order = read_order(len(text), w, first, rule, sigma)
    out = [None] * len(text)
    if direction == "forward":
        for j, i in enumerate(order):
            out[i] = text[j]
        return "".join(out)
    return "".join(text[j] for j in order)


def placement(s):
    """Ciphertext position of each published plaintext position under setting s."""
    marks = transpose([chr(0x100 + i) for i in range(N)], s)
    where = {ord(ch) - 0x100: j for j, ch in enumerate(marks)}
    return [where[i] for i in POS]


def sub_letter(ch, k, op, pa, ca):
    P, C = ALPH[pa], ALPH[ca]
    return C[(P.index(ch) + k) % 26] if op == "VIG" else C[(k - P.index(ch)) % 26]


def encipher(pt, s, order, variant, key):
    """key: list of p ints. order TS: substitute at ciphertext positions after the transposition; ST: before."""
    op, pa, ca = variant
    p = len(key)
    if order == "TS":
        t = transpose(pt, s)
        return "".join(sub_letter(ch, key[j % p], op, pa, ca) for j, ch in enumerate(t))
    t = "".join(sub_letter(ch, key[i % p], op, pa, ca) for i, ch in enumerate(pt))
    return transpose(t, s)


def key_value(c, ch, op, pa, ca):
    P, C = ALPH[pa], ALPH[ca]
    return (C.index(c) - P.index(ch)) % 26 if op == "VIG" else (C.index(c) + P.index(ch)) % 26


def passes(ct, crib_letters, s, pl=None):
    """{(order, variant): set of periods p in 1..26 at which the crib letters are consistent}."""
    pl = placement(s) if pl is None else pl
    out = {}
    for order in ("TS", "ST"):
        where = pl if order == "TS" else POS
        for variant in VARIANTS:
            ks = [key_value(ct[pl[a]], crib_letters[a], *variant) for a in range(len(POS))]
            ok = set()
            for p in range(1, 27):
                seen, good = {}, True
                for a in range(len(POS)):
                    r = where[a] % p
                    if seen.setdefault(r, ks[a]) != ks[a]:
                        good = False
                        break
                if good:
                    ok.add(p)
            out[(order, variant)] = ok
    return out


def forced(ct, crib_letters, s, order, variant, p):
    """Key residues the crib letters force, and the partial plaintext they force ('?' where undetermined)."""
    op, pa, ca = variant
    pl = placement(s)
    where = pl if order == "TS" else POS
    key = {}
    for a in range(len(POS)):
        key[where[a] % p] = key_value(ct[pl[a]], crib_letters[a], op, pa, ca)
    P, C = ALPH[pa], ALPH[ca]

    def unsub(c, k):
        return P[(C.index(c) - k) % 26] if op == "VIG" else P[(k - C.index(c)) % 26]

    if order == "TS":
        t = "".join(unsub(c, key[j % p]) if (j % p) in key else "?" for j, c in enumerate(ct))
        pt = untranspose(t, s)
    else:
        u = untranspose(ct, s)
        pt = "".join(unsub(c, key[i % p]) if (i % p) in key else "?" for i, c in enumerate(u))
    return {str(r): AZ[k] for r, k in sorted(key.items())}, pt
