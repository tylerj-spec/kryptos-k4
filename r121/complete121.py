"""R121 complete check C121 (PREREGISTRATION section 2): for a coefficient vector a (order 1 or 2) and every key state
(k_t0, ..., k_t0+L-1, d), the crib equations y(c_n) - x(p_n) = k_n are joined in a union-find with offsets; a state is
feasible if the equations are consistent and some choice of component shifts makes x injective on the crib plaintext
letters and y injective on the crib ciphertext letters (one component's shift fixed by the global shift symmetry)."""
import itertools


def keys_at(a, t0, last, state):
    L = len(a)
    ks = list(state[:L])
    d = state[L]
    while len(ks) < last - t0 + 1:
        ks.append((sum(c * ks[-j] for j, c in enumerate(a, start=1)) + d) % 26)
    return {t0 + i: v for i, v in enumerate(ks)}


def feasible_state(ct, hyp, Q, kv):
    parent, pot = {}, {}

    def find(u):
        path = []
        while parent[u] != u:
            path.append(u)
            u = parent[u]
        acc = 0
        for w in reversed(path):
            acc = (acc + pot[w]) % 26
            pot[w], parent[w] = acc, u
        return u

    for n in Q:
        xu, yu = "x" + hyp[n], "y" + ct[n]
        for u in (xu, yu):
            if u not in parent:
                parent[u], pot[u] = u, 0
        rx, ry = find(xu), find(yu)
        px, py = pot[xu] if xu != rx else 0, pot[yu] if yu != ry else 0
        if rx == ry:
            if (py - px - kv[n]) % 26:
                return False
        else:
            parent[ry] = rx
            pot[ry] = (px + kv[n] - py) % 26
    comps = {}
    for u in parent:
        r = find(u)
        comps.setdefault(r, []).append((u, pot[u] if u != r else 0))
    cl = sorted(comps.values(), key=len, reverse=True)
    cx = [[p for u, p in c if u[0] == "x"] for c in cl]
    cy = [[p for u, p in c if u[0] == "y"] for c in cl]
    if any(len(set(v)) < len(v) for v in cx + cy):
        return False
    usedx, usedy = set(cx[0]), set(cy[0])

    def bt(j):
        if j == len(cl):
            return True
        for r in range(26):
            vx = [(r + p) % 26 for p in cx[j]]
            vy = [(r + p) % 26 for p in cy[j]]
            if usedx.isdisjoint(vx) and usedy.isdisjoint(vy):
                usedx.update(vx)
                usedy.update(vy)
                if bt(j + 1):
                    return True
                usedx.difference_update(vx)
                usedy.difference_update(vy)
        return False

    return bt(1)


def decide(ct, hyp, a, drop=None, count=False):
    """(feasible, number of feasible states counted; with count=False the search stops at the first)."""
    Qall = sorted(hyp)
    t0, last = Qall[0], Qall[-1]
    Q = [n for n in Qall if n != drop]
    nf = 0
    for state in itertools.product(range(26), repeat=len(a) + 1):
        if feasible_state(ct, hyp, Q, keys_at(a, t0, last, state)):
            nf += 1
            if not count:
                return True, nf
    return nf > 0, nf


def verdict(ct, hyp, a, with_drop=True):
    if decide(ct, hyp, a)[0]:
        return "FEASIBLE"
    if not with_drop:
        return "EXCL"
    for q in sorted(hyp):
        if decide(ct, hyp, a, drop=q)[0]:
            return "EXCL"
    return "EXCL_DROP"
