"""Control P3: K3. Write the text in rows of 24, rotate the block clockwise, rewrite the result in rows of 8,
rotate clockwise again; decryption reads the final block row by row."""


def rotate(rows):
    height, width = len(rows), len(rows[0])
    return [[rows[height - 1 - r][c] for r in range(height)] for c in range(width)]


def route(n):
    idx = list(range(n))
    first = rotate([idx[i:i + 24] for i in range(0, n, 24)])
    flat = [x for row in first for x in row]
    second = rotate([flat[i:i + 8] for i in range(0, n, 8)])
    return [x for row in second for x in row]


def decrypt(ct):
    return "".join(ct[i] for i in route(len(ct)))


def encrypt(pt):
    out = [""] * len(pt)
    for k, i in enumerate(route(len(pt))):
        out[i] = pt[k]
    return "".join(out)
