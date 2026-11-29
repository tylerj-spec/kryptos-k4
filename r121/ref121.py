"""R121 reference (PREREGISTRATION section 2): per key state, a depth-first search over plaintext-letter values with
propagation through y(c_n) - x(p_n) = k_n, checking consistency and injectivity directly; no union-find. Shares only
the key-state enumeration with C121."""
import itertools


def key_values(a, t0, last, state):
    L = len(a)
    seq = list(state[:L])
    while len(seq) < last - t0 + 1:
        n = len(seq)
        seq.append((sum(a[j - 1] * seq[n - j] for j in range(1, L + 1)) + state[L]) % 26)
    return seq


def state_ok(eqs, xs):
    adjx, adjy = {}, {}
    for p, c, k in eqs:
        adjx.setdefault(p, []).append((c, k))
        adjy.setdefault(c, []).append((p, k))
    X, Y = {}, {}

    def prop(stack):
        while stack:
            kind, u = stack.pop()
            if kind == "x":
                for c, k in adjx.get(u, []):
                    v = (X[u] + k) % 26
                    if c in Y:
                        if Y[c] != v:
                            return False
                    elif v in Y.values():
                        return False
                    else:
                        Y[c] = v
                        stack.append(("y", c))
            else:
                for p, k in adjy.get(u, []):
                    v = (Y[u] - k) % 26
                    if p in X:
                        if X[p] != v:
                            return False
                    elif v in X.values():
                        return False
                    else:
                        X[p] = v
                        stack.append(("x", p))
        return True

    def dfs(i, first):
        while i < len(xs) and xs[i] in X:
            i += 1
        if i == len(xs):
            return True
        for v in ([0] if first else range(26)):
            if v in X.values():
                continue
            sx, sy = dict(X), dict(Y)
            X[xs[i]] = v
            if prop([("x", xs[i])]) and dfs(i + 1, False):
                return True
            X.clear()
            X.update(sx)
            Y.clear()
            Y.update(sy)
        return False

    return dfs(0, True)


def decide(ct, hyp, a, drop=None, count=False):
    Qall = sorted(hyp)
    t0, last = Qall[0], Qall[-1]
    Q = [n for n in Qall if n != drop]
    xs = sorted({hyp[n] for n in Q})
    nf = 0
    for state in itertools.product(range(26), repeat=len(a) + 1):
        seq = key_values(a, t0, last, state)
        if state_ok([(hyp[n], ct[n], seq[n - t0]) for n in Q], xs):
            nf += 1
            if not count:
                return True, nf
    return nf > 0, nf


def verdict(ct, hyp, a, with_drop=True):
    if decide(ct, hyp, a)[0]:
        return "FEASIBLE"
    if not with_drop:
        return "EXCL"
    return "EXCL_DROP" if not any(decide(ct, hyp, a, drop=q)[0] for q in sorted(hyp)) else "EXCL"
