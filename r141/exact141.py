#!/usr/bin/env python3
"""R141 exact checks (type B, counts only). Families F13 progressive keyword key, F14 any decimal key stream, F17
ciphertext autokey; error modes E0, DROP, X+-1, X+-2, Y+-1 (F13) and SLIP(e) (F17). See r141/PREREGISTRATION.md.
Functions take a carved ciphertext (string of A-Z) and a crib dict {position: letter}; they return feasible-setting
counts. No plaintext or key letter is ever written."""
import numpy as np

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALPHS = {"AZ": AZ, "KRY": "KRYPTOSABCDEFGHIJLMNQUVWXZ", "PALP": "PALIMSETBCDFGHJKNOQRUVWXYZ",
         "ABSP": "ABSCIDEFGHJKLMNOPQRTUVWXYZ"}
RANK = {a: {ch: i for i, ch in enumerate(s)} for a, s in ALPHS.items()}
OPS = ("VIG", "VARB", "BEAU")
RUN_A, RUN_B = range(21, 34), range(63, 74)
POS = list(RUN_A) + list(RUN_B)
SHIFT_MODES = {"X-1": ("X", -1), "X+1": ("X", 1), "X-2": ("X", -2), "X+2": ("X", 2), "Y-1": ("Y", -1), "Y+1": ("Y", 1)}
SLIP_E = range(34, 64)
NODE_CAP = 10 ** 6
S = np.arange(1, 26)


# ------------------------------------------------------------------ observation lists per mode
def obs_shift(ct, crib, mode, drop=None):
    """[(key_index, cipher_letter, plain_letter)] for F13/F14. mode 'E0' or a SHIFT_MODES key; drop = a position."""
    out = []
    for j in POS:
        if j == drop:
            continue
        ci, ki = j, j
        if mode != "E0" and j in RUN_B:
            frame, d = SHIFT_MODES[mode]
            if frame == "X":
                ci = j + d
            else:
                ki = j + d
        if 0 <= ci < len(ct):
            out.append((ki, ct[ci], crib[j]))
    return out


def obs_autokey(ct, crib, L, slip=None, drop=None):
    """[(cipher_letter or None, plain_letter, key_letter or None)] for F17 at lag L. slip = ('drop'|'insert', e)."""
    def cprime(k):                          # original enciphered letter at original index k, or None if lost/seed
        if k < 0:
            return None
        if slip is None:
            return ct[k] if k < len(ct) else None
        kind, e = slip
        if kind == "drop":
            if k < e:
                return ct[k]
            return None if k == e else (ct[k - 1] if k - 1 < len(ct) else None)
        return ct[k] if k < e else (ct[k + 1] if k + 1 < len(ct) else None)
    out = []
    for j in POS:
        if j == drop:
            continue
        out.append((cprime(j), crib[j], cprime(j - L)))
    return out


# ------------------------------------------------------------------ F13 progressive keyword key
def implied_keys(obs):
    """For each of the 48 (PA, CA, op) settings: implied key vector over the observations. Returns (labels, K, idx)."""
    labels, rows = [], []
    for pa in ALPHS:
        for ca in ALPHS:
            P = np.array([RANK[pa][p] for _, _, p in obs])
            Q = np.array([RANK[ca][c] for _, c, _ in obs])
            for op in OPS:
                k = {"VIG": Q - P, "VARB": P - Q, "BEAU": Q + P}[op] % 26
                labels.append((pa, ca, op))
                rows.append(k)
    return labels, np.array(rows), np.array([ki for ki, _, _ in obs])


def band(checks):
    return "0" if checks <= 0 else ("1-2" if checks <= 2 else "3+")


def f13_probe(obs, label, m, r, s_, with_drop=False):
    """Main-path feasibility of one F13 setting (label = (PA, CA, op)), using the same vectorised check as f13_counts."""
    labels, K, idx = implied_keys(obs)
    li = labels.index(label)
    n = len(idx)
    pa_, pb_ = np.triu_indices(n, 1)
    cls, blk = (idx + r) % m, (idx + r) // m
    same = cls[pa_] == cls[pb_]
    dk = (K[li, pa_] - K[li, pb_]) % 26
    viol = same & (((dk - s_ * (blk[pa_] - blk[pb_])) % 26) != 0)
    if not with_drop:
        return not viol.any()
    cnt = np.bincount(pa_[viol], minlength=n) + np.bincount(pb_[viol], minlength=n)
    return (not viol.any()) or int(cnt.max()) == int(viol.sum())


def f13_counts(obs, with_drop=False):
    """Feasible-setting counts over m 1-26, phase r, step s 1-25 and the 48 (PA, CA, op) settings, by check band.
    A setting's checks = observations minus nonempty residue classes (one fewer under DROP)."""
    labels, K, idx = implied_keys(obs)
    n = len(idx)
    pa_, pb_ = np.triu_indices(n, 1)
    dk = (K[:, pa_] - K[:, pb_]) % 26                       # (48, P)
    out = {"exact": {"0": 0, "1-2": 0, "3+": 0}, "drop": {"0": 0, "1-2": 0, "3+": 0},
           "settings": {"0": 0, "1-2": 0, "3+": 0}, "exact_3plus_by_m": {}}
    for m in range(1, 27):
        r = np.arange(m)[:, None]
        cls, blk = (idx[None, :] + r) % m, (idx[None, :] + r) // m
        checks = n - np.array([len(set(row.tolist())) for row in cls])          # (m,)
        rr, pp = np.nonzero(cls[:, pa_] == cls[:, pb_])      # same-class (phase, pair) items
        nviol = np.zeros((K.shape[0], 25, m), dtype=np.int64)
        okd = None
        if len(rr):
            db = (blk[rr, pa_[pp]] - blk[rr, pb_[pp]])
            viol = ((dk[:, pp][:, None, :] - S[None, :, None] * db[None, None, :]) % 26) != 0   # (48, 25, items)
            R = np.zeros((len(rr), m), dtype=np.int64)
            R[np.arange(len(rr)), rr] = 1
            nviol = viol.astype(np.int64) @ R                   # (48, 25, m)
            if with_drop:
                X = np.zeros((len(rr), m * n), dtype=np.int64)
                X[np.arange(len(rr)), rr * n + pa_[pp]] = 1
                X[np.arange(len(rr)), rr * n + pb_[pp]] = 1
                per = (viol.astype(np.int64) @ X).reshape(K.shape[0], 25, m, n).max(-1)
                okd = (nviol == 0) | (per == nviol)
        elif with_drop:
            okd = np.ones_like(nviol, dtype=bool)
        oke = nviol == 0
        for ri in range(m):
            b, bd = band(int(checks[ri])), band(int(checks[ri]) - 1)
            out["settings"][b] += K.shape[0] * 25
            out["exact"][b] += int(oke[:, :, ri].sum())
            if with_drop:
                out["drop"][bd] += int(okd[:, :, ri].sum())
        out["exact_3plus_by_m"][m] = int(sum(oke[:, :, ri].sum() for ri in range(m) if checks[ri] >= 3))
    return out


# ------------------------------------------------------------------ F14 any decimal stream
def window(op, p_rank):
    base = {"VIG": [(p_rank + d) % 26 for d in range(10)], "VARB": [(p_rank - d) % 26 for d in range(10)],
            "BEAU": [(d - p_rank) % 26 for d in range(10)]}[op]
    m = 0
    for v in base:
        m |= 1 << v
    return m


def match_ok(masks):
    """Distinct values for every letter within its mask (augmenting paths)."""
    owner = {}

    def aug(x, seen):
        m = masks[x]
        while m:
            v = (m & -m).bit_length() - 1
            m &= m - 1
            if v in seen:
                continue
            seen.add(v)
            if v not in owner or aug(owner[v], seen):
                owner[v] = x
                return True
        return False
    return all(aug(x, set()) for x in masks)


def f14_feasible(obs, pa, op):
    masks = {}
    for _, c, p in obs:
        masks[c] = masks.get(c, (1 << 26) - 1) & window(op, RANK[pa][p])
        if not masks[c]:
            return False
    return match_ok(masks)


# ------------------------------------------------------------------ F17 ciphertext autokey
def f17b_feasible(obs, pa, op):
    val, used = {}, {}
    for c, p, k in obs:
        if c is None or k is None:
            continue
        P, K = RANK[pa][p], RANK[pa][k]
        v = {"VIG": P + K, "VARB": P - K, "BEAU": K - P}[op] % 26
        if val.setdefault(c, v) != v or used.setdefault(v, c) != c:
            return False
    return True


def f17a_status(obs, pa, op):
    """'SAT' / 'UNSAT' / 'UNKNOWN'. Equations x = sg*y + w between cipher-letter ranks."""
    adj = {}
    for c, p, k in obs:
        if c is None or k is None:
            continue
        P = RANK[pa][p]
        # VIG: Q(c) = Q(k) + P ; VARB: Q(c) = -Q(k) + P ; BEAU: Q(c) = Q(k) - P
        sg, w = {"VIG": (1, P), "VARB": (-1, P), "BEAU": (1, -P)}[op]
        adj.setdefault(c, []).append((k, sg, w))            # Q(c) = sg*Q(k) + w
        adj.setdefault(k, []).append((c, sg, -sg * w))      # Q(k) = sg*Q(c) - sg*w  (sg = +-1 is its own inverse)
    seen, comps = set(), []
    for root in adj:
        if root in seen:
            continue
        comp, stack = [], [root]
        seen.add(root)
        while stack:
            x = stack.pop()
            comp.append(x)
            for y, _, _ in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        opts = []
        if all(sg == 1 for x in comp for _, sg, _ in adj[x]):   # pure differences: solve once, then rotate
            v, q = {root: 0}, [root]
            while q:
                x = q.pop()
                for y, _, w in adj[x]:
                    want = (v[x] + w) % 26
                    if y in v:
                        if v[y] != want:
                            return "UNSAT"
                    else:
                        v[y] = want
                        q.append(y)
            if len(set(v.values())) != len(v):
                return "UNSAT"
            m0 = 0
            for val in v.values():
                m0 |= 1 << val
            comps.append(sorted({((m0 << t) | (m0 >> (26 - t))) & ((1 << 26) - 1) for t in range(26)}))
            continue
        for t in range(26):
            v, ok, q = {root: t}, True, [root]
            while q and ok:
                x = q.pop()
                for y, sg, w in adj[x]:
                    want = (sg * v[x] + w) % 26
                    if y in v:
                        if v[y] != want:
                            ok = False
                            break
                    else:
                        v[y] = want
                        q.append(y)
            if ok and len(set(v.values())) == len(v):
                m = 0
                for val in v.values():
                    m |= 1 << val
                opts.append(m)
        if not opts:
            return "UNSAT"
        comps.append(sorted(set(opts)))
    comps.sort(key=len)
    nodes = [0]

    def dfs(i, used):
        if i == len(comps):
            return True
        for m in comps[i]:
            nodes[0] += 1
            if nodes[0] > NODE_CAP:
                raise TimeoutError
            if not (m & used) and dfs(i + 1, used | m):
                return True
        return False
    try:
        return "SAT" if dfs(0, 0) else "UNSAT"
    except TimeoutError:
        return "UNKNOWN"


# ------------------------------------------------------------------ per-ciphertext driver
def all_counts(ct, crib):
    """Feasible-setting counts for every family and mode. Returns a JSON-ready dict."""
    res = {"F13": {}, "F14": {}, "F17a": {}, "F17b": {}}
    e0 = obs_shift(ct, crib, "E0")
    r0 = f13_counts(e0, with_drop=True)
    res["F13"]["E0"], res["F13"]["DROP"], res["F13"]["settings_by_band"] = r0["exact"], r0["drop"], r0["settings"]
    res["F13"]["E0_3plus_by_m"] = r0["exact_3plus_by_m"]
    for md in SHIFT_MODES:
        res["F13"][md] = f13_counts(obs_shift(ct, crib, md))["exact"]
    f14 = {}
    for pa in ALPHS:
        for op in OPS:
            lab = f"{pa}/{op}"
            f14.setdefault("E0", {})[lab] = f14_feasible(e0, pa, op)
            f14.setdefault("DROP", {})[lab] = any(f14_feasible(obs_shift(ct, crib, "E0", drop=j), pa, op) for j in POS)
            for md in ("X-1", "X+1", "X-2", "X+2"):
                f14.setdefault(md, {})[lab] = f14_feasible(obs_shift(ct, crib, md), pa, op)
    res["F14"] = {md: sum(v.values()) for md, v in f14.items()}
    res["F14_labels_feasible"] = {md: sorted(k for k, v in d.items() if v) for md, d in f14.items()}
    for var in ("F17a", "F17b"):
        cnt = {md: {"0": 0, "1-2": 0, "3+": 0} for md in ("E0", "DROP", "SLIP_drop", "SLIP_insert")}
        cnt["UNKNOWN"] = 0
        cnt["E0_3plus_lags"] = []
        cnt["by_lag"] = {md: [0] * 97 for md in ("E0", "DROP", "SLIP_drop", "SLIP_insert")}
        cnt["equations_by_lag"] = [0] + [sum(1 for j in POS if j - L >= 0) for L in range(1, 97)]
        for L in range(1, 97):
            neq = sum(1 for j in POS if j - L >= 0)
            b = band(neq)
            variants = {"E0": [obs_autokey(ct, crib, L)],
                        "DROP": [obs_autokey(ct, crib, L, drop=j) for j in POS],
                        "SLIP_drop": [obs_autokey(ct, crib, L, slip=("drop", e)) for e in SLIP_E],
                        "SLIP_insert": [obs_autokey(ct, crib, L, slip=("insert", e)) for e in SLIP_E]}
            for pa in ALPHS:
                for op in OPS:
                    e0_hit = None
                    for md, lists in variants.items():
                        if md == "DROP" and e0_hit:
                            cnt[md][band(neq - 1)] += 1
                            cnt["by_lag"][md][L] += 1
                            continue
                        hit, unk = False, False
                        for ob in {tuple(o) for o in map(tuple, lists)}:
                            if var == "F17b":
                                st = "SAT" if f17b_feasible(ob, pa, op) else "UNSAT"
                            else:
                                st = f17a_status(ob, pa, op)
                            if st == "SAT":
                                hit = True
                                break
                            unk |= st == "UNKNOWN"
                        cnt[md][band(neq - 1) if md == "DROP" else b] += hit
                        cnt["by_lag"][md][L] += hit
                        cnt["UNKNOWN"] += (unk and not hit)
                        if md == "E0":
                            e0_hit = hit
                            if hit and neq >= 3 and L not in cnt["E0_3plus_lags"]:
                                cnt["E0_3plus_lags"].append(L)
        res[var] = cnt
    return res
