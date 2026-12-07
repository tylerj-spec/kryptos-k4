#!/usr/bin/env python3
"""P33 development solver (SOLVER role). Sees only ciphertexts and the public menu; synthetic use only.

Every in-menu family except the running key is solved by one search: a class assignment cls[j] (which key value
governs position j) and a table P_all[v, j] (the plaintext letter at j if its class takes value v, v = 0..25).
  D1  periodic:   cls[j] = j mod p,             P_all[v, j] = dec(c[j], key rank v)
  D4  routed:     cls[j] = route[j] mod m,      same table
  D3  turned+per: D1 on the ciphertext, then the inverse sheet turns applied to the text
  O3  autokey:    cls[j] = j mod L,             P_all[v, j] = chain value at j when chain j mod L starts at letter v;
                  the primer letters (key at j < L) are scored as a second English stream
  D2  turns only: every sheet pair is enumerated
Values are initialised from unigram fit and improved by coordinate ascent on quadgram score (all 26 values of one
class at a time, sweeps until no gain). The running key (O1) is delegated to R59's frozen beam solver when its
binary and model are given; O2 has no solver (DESIGN 9.6). Each family's best score is reported per letter.
"""
import itertools
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "p32"))
import grammar as G  # noqa: E402
import lm33 as L  # noqa: E402

N = 97
MODES = ("VIG", "VARB", "BEAU")
WIDTHS = range(4, 25)
O3_LAGS = tuple(range(24, 34))          # pilot finding: lags 48-72 are not identifiable at 97 letters (PILOT.md)


# ---------------------------------------------------------------- tableau in rank space
def dec_table(c, alpha, mode):
    """P_all[v, j]: plaintext letter (0-25) at j when the key rank is v (key alphabet = cipher alphabet)."""
    rank, let = L.alph_arrays(alpha)
    x = rank[c][None, :]
    v = np.arange(26)[:, None]
    if mode == "VIG":
        pr = x - v
    elif mode == "VARB":
        pr = x + v
    else:
        pr = v - x
    return let[pr % 26]


def key_letters(c, p, alpha, mode):
    """Key letters implied by ciphertext c and plaintext p (both int arrays)."""
    rank, let = L.alph_arrays(alpha)
    x, y = rank[c], rank[p]
    if mode == "VIG":
        kr = x - y
    elif mode == "VARB":
        kr = y - x
    else:
        kr = x + y
    return let[kr % 26]


# ---------------------------------------------------------------- generic class-value search
def climb(P_all, cls, m, post=None, extra=None, init=None, max_sweeps=8):
    """Coordinate ascent over m class values. post: index array applied to the text before scoring.
    extra: (K_all, kcls) second stream scored too (K_all[v, i] for i in kcls positions)."""
    n = P_all.shape[1]
    idx = np.arange(n)
    if init is None:
        U = L.UNI[P_all]                                     # 26 x n
        onehot = np.zeros((n, m))
        onehot[idx, cls] = 1
        init = np.argmax(U @ onehot, axis=0)
    u = np.array(init, dtype=np.int64)
    members = [np.nonzero(cls == c)[0] for c in range(m)]

    def score_batch(T):
        s = L.qscore(T[:, post] if post is not None else T)
        if extra is not None:
            K_all, kcls = extra
            KT = K_all[uu_batch[:, kcls], np.arange(K_all.shape[1])]
            s = s + L.qscore(KT)
        return s

    best = None
    for _ in range(max_sweeps):
        changed = False
        for c in range(m):
            base = P_all[u[cls], idx]
            T = np.repeat(base[None, :], 26, axis=0)
            T[:, members[c]] = P_all[:, members[c]]
            uu_batch = np.repeat(u[None, :], 26, axis=0)
            uu_batch[:, c] = np.arange(26)
            s = score_batch(T)
            k = int(np.argmax(s))
            if best is None or s[k] > best + 1e-9:
                if u[c] != k:
                    changed = True
                u[c] = k
                best = float(s[k])
        if not changed:
            break
    text = P_all[u[cls], idx]
    if post is not None:
        text = text[post]
    return best, u, text


# ---------------------------------------------------------------- transposition tables
def turn_perm(n, widths, cw):
    idx = list(range(n))
    for w in widths:
        p = G.irregular_turn_perm(n, w, cw)
        idx = [idx[q] for q in p]
    return np.array(idx)


_TURNS = {}


def two_turn_inverses(n=N):
    if n not in _TURNS:
        out = []
        for w1, w2 in itertools.product(WIDTHS, WIDTHS):
            for cw in (True, False):
                P = turn_perm(n, (w1, w2), cw)
                out.append(((w1, w2), cw, np.argsort(P)))
        _TURNS[n] = out
    return _TURNS[n]


_ROUTES = {}


def routes(n=N):
    if n not in _ROUTES:
        out = []
        for cw in (True, False):
            for w in WIDTHS:
                out.append(((w,), cw, turn_perm(n, (w,), cw)))
            for w1, w2 in itertools.product(WIDTHS, WIDTHS):
                out.append(((w1, w2), cw, turn_perm(n, (w1, w2), cw)))
        _ROUTES[n] = out
    return _ROUTES[n]


# ---------------------------------------------------------------- family solvers
def per_letter(score, n):
    return score / (n - 3)


def solve_D2(c):
    best = None
    T = []
    meta = []
    for widths, cw, inv in two_turn_inverses(len(c)):
        T.append(c[inv])
        meta.append((widths, cw))
    T = np.array(T)
    s = L.qscore(T)
    k = int(np.argmax(s))
    widths, cw = meta[k]
    best = {"family": "D2", "score": per_letter(s[k], len(c)), "plaintext": L.to_str(T[k]),
            "claim": {"family": "D2", "widths": list(widths), "clockwise": cw}}
    return best


def multi_climb(P_all, cls, m, restarts, seed, **kw):
    """climb from the unigram start and from `restarts` random starts; best result."""
    best = climb(P_all, cls, m, **kw)
    rng = np.random.default_rng(seed)
    for _ in range(restarts):
        r = climb(P_all, cls, m, init=rng.integers(0, 26, m), **kw)
        if r[0] > best[0]:
            best = r
    return best


def solve_periodic(c, periods=range(2, 16), alphas=("AZ", "KA"), restarts=3):
    best = None
    for a, mode, p in itertools.product(alphas, MODES, periods):
        P_all = dec_table(c, L.ALPHS[a], mode)
        cls = np.arange(len(c)) % p
        s, u, text = multi_climb(P_all, cls, p, restarts, seed=p)
        rank, let = L.alph_arrays(L.ALPHS[a])
        kw = L.to_str(let[u])
        cand = {"family": "D1", "score": per_letter(s, len(c)), "plaintext": L.to_str(text),
                "claim": {"family": "D1", "alphabet": a, "mode": mode, "keyword": kw}, "period": p}
        if best is None or cand["score"] > best["score"]:
            best = cand
    return best


def solve_D3(c, periods=range(4, 13), alphas=("AZ", "KA"), keep=20):
    turns = two_turn_inverses(len(c))
    invs = np.array([t[2] for t in turns])
    best = None
    for a, mode, p in itertools.product(alphas, MODES, periods):
        P_all = dec_table(c, L.ALPHS[a], mode)
        cls = np.arange(len(c)) % p
        U = L.UNI[P_all]
        onehot = np.zeros((len(c), p))
        onehot[np.arange(len(c)), cls] = 1
        u0 = np.argmax(U @ onehot, axis=0)
        T = P_all[u0[cls], np.arange(len(c))]
        s = L.qscore(T[invs])
        for k in np.argsort(-s)[:keep]:
            sc, u, text = climb(P_all, cls, p, post=invs[k], init=u0)
            rank, let = L.alph_arrays(L.ALPHS[a])
            widths, cw, _ = turns[k]
            cand = {"family": "D3", "score": per_letter(sc, len(c)), "plaintext": L.to_str(text),
                    "claim": {"family": "D3", "alphabet": a, "mode": mode, "keyword": L.to_str(let[u]),
                              "widths": list(widths), "clockwise": cw}}
            if best is None or cand["score"] > best["score"]:
                best = cand
    return best


def solve_D4(c, ms=range(4, 13), alphas=("AZ", "KA"), keep=24):
    n = len(c)
    rts = routes(n)
    pre = []
    for a, mode in itertools.product(alphas, MODES):
        P_all = dec_table(c, L.ALPHS[a], mode)
        U = L.UNI[P_all]
        for ri, (widths, cw, route) in enumerate(rts):
            for m in ms:
                cls = route % m
                onehot = np.zeros((n, m))
                onehot[np.arange(n), cls] = 1
                u0 = np.argmax(U @ onehot, axis=0)
                pre.append((float(L.qscore(P_all[u0[cls], np.arange(n)])), a, mode, ri, m))
    pre.sort(key=lambda t: -t[0])
    best = None
    seen = set()
    for _, a, mode, ri, m in pre:
        if len(seen) >= keep:
            break
        if (a, mode, ri, m) in seen:
            continue
        seen.add((a, mode, ri, m))
        widths, cw, route = rts[ri]
        P_all = dec_table(c, L.ALPHS[a], mode)
        cls = route % m
        sc, u, text = climb(P_all, cls, m)
        rank, let = L.alph_arrays(L.ALPHS[a])
        cand = {"family": "D4", "score": per_letter(sc, n), "plaintext": L.to_str(text),
                "claim": {"family": "D4", "alphabet": a, "mode": mode, "keyword": L.to_str(let[u]),
                          "route_widths": list(widths), "route_clockwise": cw}}
        if best is None or cand["score"] > best["score"]:
            best = cand
    return best


def autokey_tables(c, alpha, mode, lag):
    """P_all[v, j] (chain value at j when chain j mod lag starts with plaintext letter v) and K_all[v, i] (primer
    letter at i < lag when p[i] = v)."""
    n = len(c)
    rank, let = L.alph_arrays(alpha)
    D = dec_table(c, alpha, mode)                        # D[keyrank, j]
    P_all = np.zeros((26, n), dtype=np.int64)
    P_all[:, :lag] = np.arange(26)[:, None]
    for j in range(lag, n):
        P_all[:, j] = D[rank[P_all[:, j - lag]], j]
    K_all = np.stack([key_letters(c[:lag], np.full(lag, v), alpha, mode) for v in range(26)])
    return P_all, K_all


# ---------------------------------------------------------------- O3: exact quadgram DP on the autokey chain
# With cls[j] = j mod L, the quadgram at j couples classes j, j+1, j+2, j+3 (mod L) only, so the objective is a cyclic
# chain of 4-class factors f_r (plaintext quadgrams starting at j = r mod L, plus primer quadgrams starting at r).
# The linear part (r = 0..L-4) is maximised exactly by dynamic programming over class triples (26^3 states); the three
# wrap factors are added exactly by conditioning on the first triple, for the best few start triples (pilot, PILOT.md).
Q4 = L.Q.astype(np.float32).reshape(26, 26, 26, 26)
NEG = np.float32(-1e9)


def chain_factors(P_all, K_all, m):
    n = P_all.shape[1]
    f = [np.zeros((26,) * 4, np.float32) for _ in range(m)]
    for j in range(n - 3):
        f[j % m] += Q4[np.ix_(P_all[:, j], P_all[:, j + 1], P_all[:, j + 2], P_all[:, j + 3])]
    if K_all is not None:
        for r in range(m - 3):
            f[r] += Q4[np.ix_(K_all[:, r], K_all[:, r + 1], K_all[:, r + 2], K_all[:, r + 3])]
    return f


def chain_start_values(f, m):
    """B[s0, s1, s2]: best linear-part score given the first three class values."""
    B = np.zeros((26, 26, 26), np.float32)
    for t in range(m - 4, -1, -1):
        B = (f[t] + B[None, :, :, :]).max(axis=3)
    return B


def chain_dp_from(f, m, s):
    """Exact optimum of the full cyclic objective with (u0, u1, u2) = s."""
    s0, s1, s2 = s
    V_ = np.full((26, 26, 26), NEG, np.float32)
    V_[s0, s1, s2] = 0
    back = []
    for t in range(m - 3):
        T = V_[:, :, :, None] + f[t]
        arg = T.argmax(axis=0)
        V_ = np.take_along_axis(T, arg[None], 0)[0]
        back.append(arg)
    tot = V_ + (f[m - 3][:, :, :, s0] + f[m - 2][:, :, s0, s1][None, :, :] + f[m - 1][:, s0, s1, s2][None, None, :])
    k = np.unravel_index(int(tot.argmax()), tot.shape)
    u = [0] * m
    u[m - 3], u[m - 2], u[m - 1] = (int(x) for x in k)
    for t in range(m - 4, -1, -1):
        u[t] = int(back[t][u[t + 1], u[t + 2], u[t + 3]])
    return float(tot[k]), np.array(u, dtype=np.int64)


def chain_dp(P_all, K_all, m, starts=3):
    """Best class values for cls[j] = j mod m (m >= 6) under quadgrams of the text (+ the second stream K_all)."""
    assert m >= 6
    f = chain_factors(P_all, K_all, m)
    B = chain_start_values(f, m)
    order = np.argsort(B, axis=None)[::-1][:starts]
    queue = [tuple(int(x) for x in np.unravel_index(i, B.shape)) for i in order]
    seen, best = set(), None
    while queue:
        s = queue.pop(0)
        if s in seen:
            continue
        seen.add(s)
        sc, u = chain_dp_from(f, m, s)
        nxt = tuple(int(x) for x in u[:3])
        if nxt not in seen:
            queue.append(nxt)
        if best is None or sc > best[0]:
            best = (sc, u)
    return best


def lm_beam(P_all, K_all, m, lm, width):
    """Chain-aware beam under the order-K model: classes assigned in order 0..m-1; each text position is scored at
    the step that assigns the last class in its model window (later chain letters give look-ahead); second-stream
    letter t is scored at step t. Returns hypotheses (best first) and their scores."""
    n, K = P_all.shape[1], lm.K
    steps = [[] for _ in range(m)]
    for i in range(n):
        steps[max(x % m for x in range(max(0, i - (K - 1)), i + 1))].append(i)
    U, s = np.zeros((1, 0), dtype=np.int64), np.zeros(1)
    for t in range(m):
        b = U.shape[0]
        U2 = np.concatenate([np.repeat(U, 26, 0), np.tile(np.arange(26), b)[:, None]], 1)
        s2 = np.repeat(s, 26)
        for i in steps[t]:
            k = min(i, K - 1)
            idx = np.zeros(U2.shape[0], dtype=np.int64)
            for ip in range(i - k, i + 1):
                idx = idx * 26 + P_all[U2[:, ip % m], ip]
            s2 = s2 + lm.T[k + 1][idx]
        if K_all is not None:
            k = min(t, K - 1)
            idx = np.zeros(U2.shape[0], dtype=np.int64)
            for ip in range(t - k, t + 1):
                idx = idx * 26 + K_all[U2[:, ip], ip]
            s2 = s2 + lm.T[k + 1][idx]
        if U2.shape[0] > width:
            keep = np.argpartition(-s2, width)[:width]
            U2, s2 = U2[keep], s2[keep]
        U, s = U2, s2
    o = np.argsort(-s)
    return U[o], s[o]


def lm_total(P_all, K_all, m, U, lm):
    n = P_all.shape[1]
    idx = np.arange(n)
    z = lm.score(P_all[U[:, idx % m], idx])
    if K_all is not None:
        z = z + lm.score(K_all[U, np.arange(m)])
    return z


def lm_polish(P_all, K_all, m, u, lm, max_sweeps=10):
    """Coordinate ascent of the order-K model score (one class at a time, all 26 values)."""
    u = np.array(u, dtype=np.int64)
    best = float(lm_total(P_all, K_all, m, u[None], lm)[0])
    for _ in range(max_sweeps):
        changed = False
        for c in range(m):
            U = np.repeat(u[None], 26, 0)
            U[:, c] = np.arange(26)
            s = lm_total(P_all, K_all, m, U, lm)
            k = int(np.argmax(s))
            if s[k] > best + 1e-6:
                u, best, changed = U[k].copy(), float(s[k]), True
        if not changed:
            break
    return best, u


def solve_O3(c, lags=O3_LAGS, alphas=("AZ", "KA"), lm=None, top=3, width=20000):
    """Stage 1: exact quadgram DP (then quadgram coordinate polish) for every alphabet x mode x lag.
    Stage 2 (when R59's order-6 model is given): for the `top` configurations by stage-1 score, a chain-aware beam
    under the order-6 model plus the DP optimum, each polished under that model; the best by order-6 score per
    letter wins. `score` is always the quadgram score per quadgram of the final text and primer."""
    n = len(c)
    stage1 = []
    for a, mode, lag in itertools.product(alphas, MODES, [x for x in lags if 6 <= x < n - 3]):
        P_all, K_all = autokey_tables(c, L.ALPHS[a], mode, lag)
        cls = np.arange(n) % lag
        _, u0 = chain_dp(P_all, K_all, lag)
        sc, u, _ = climb(P_all, cls, lag, extra=(K_all, np.arange(lag)), init=u0)
        stage1.append((sc / (n - 3 + lag - 3), a, mode, lag, u, P_all, K_all))
    stage1.sort(key=lambda x: -x[0])

    def cand(a, mode, lag, u, P_all, K_all, lm_per=None):
        idx = np.arange(n)
        text = P_all[u[idx % lag], idx]
        primer = K_all[u, np.arange(lag)]
        q = float(L.qscore(text) + L.qscore(primer)) / (n - 3 + lag - 3)
        out = {"family": "O3", "score": q, "plaintext": L.to_str(text),
               "claim": {"family": "O3", "alphabet": a, "mode": mode, "lag": lag, "primer": L.to_str(primer)}}
        if lm_per is not None:
            out["lm6"] = lm_per
        return out

    if lm is None:
        q, a, mode, lag, u, P_all, K_all = stage1[0]
        return cand(a, mode, lag, u, P_all, K_all)
    best = None
    for q, a, mode, lag, u, P_all, K_all in stage1[:top]:
        U, _ = lm_beam(P_all, K_all, lag, lm, width)
        for start in (u, U[0]):
            z, v = lm_polish(P_all, K_all, lag, start, lm)
            per = z / (n + lag)
            if best is None or per > best[0]:
                best = (per, a, mode, lag, v, P_all, K_all)
    per, a, mode, lag, v, P_all, K_all = best
    return cand(a, mode, lag, v, P_all, K_all, lm_per=per)


# ---------------------------------------------------------------- running key via R59's frozen solver
def solve_O1_batch(items, rk_bin, lm, words, beam=100000, topn=2000, procs=4):
    """items: [(id, ciphertext)] -> {id: candidate}. R59's conventions AZ/KRY x VIG/BEAU (VARB = BEAU, roles swapped)."""
    out = {}
    if not items:
        return out
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        shards = [items[i::procs] for i in range(procs)]
        ps = []
        for i, sh in enumerate(shards):
            if not sh:
                continue
            (td / f"in{i}.tsv").write_text("".join(f"{a}\t{b}\n" for a, b in sh))
            ps.append(subprocess.Popen([str(rk_bin), str(lm), str(words), str(td / f"in{i}.tsv"), str(td / f"out{i}.jsonl"),
                                        str(beam), str(topn), "1", "AZ_VIG,AZ_BEAU,KRY_VIG,KRY_BEAU", "3", "20000"],
                                       stderr=subprocess.DEVNULL))
        for p in ps:
            p.wait()
        for i in range(len(ps)):
            for line in (td / f"out{i}.jsonl").read_text().splitlines():
                r = json.loads(line)
                out[r["id"]] = r
    return out


# ---------------------------------------------------------------- D1 with a keyword alphabet (Quagmire III type)
def keyword_alphabets(lo=5, hi=10, top=30000):
    """Distinct keyword alphabets (prefix form) from the public menu's word list (lengths lo..hi)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import builder as B  # noqa: E402  (public menu: the registered word list)
    words = B.keyword_list(top=top)
    out = {}
    for n in range(lo, hi + 1):
        for w in words.get(n, []):
            a = G.keyed_alphabet(w)
            out.setdefault(a, w)
    return [(w, a) for a, w in out.items()]


_KW = None


def solve_D1_word(c, periods=range(4, 13), keep=150):
    global _KW
    if _KW is None:
        _KW = keyword_alphabets()
    n = len(c)
    idx = np.arange(n)
    onehots = {}
    for p in periods:
        oh = np.zeros((n, p))
        oh[idx, idx % p] = 1
        onehots[p] = oh
    pre = []
    for wi, (w, a) in enumerate(_KW):
        for mode in MODES:
            P_all = dec_table(c, a, mode)
            U = L.UNI[P_all]
            for p in periods:
                cls = idx % p
                u0 = np.argmax(U @ onehots[p], axis=0)
                pre.append((float(L.qscore(P_all[u0[cls], idx])), wi, mode, p))
    pre.sort(key=lambda t: -t[0])
    best = None
    for _, wi, mode, p in pre[:keep]:
        w, a = _KW[wi]
        P_all = dec_table(c, a, mode)
        sc, u, text = climb(P_all, idx % p, p)
        rank, let = L.alph_arrays(a)
        cand = {"family": "D1", "score": per_letter(sc, n), "plaintext": L.to_str(text),
                "claim": {"family": "D1", "alphabet": "WORD", "alphabet_word": w, "mode": mode,
                          "keyword": L.to_str(let[u])}, "period": p}
        if best is None or cand["score"] > best["score"]:
            best = cand
    return best


# ---------------------------------------------------------------- carving omission (K2 type) for keyed tableaux
def guess_letter(text, x):
    """Most likely letter to restore at x (quadgram score of the 98-letter text)."""
    best, bl = None, 0
    for v in range(26):
        t = np.concatenate([text[:x], [v], text[x:]])
        sc = L.qscore(t[max(0, x - 3):x + 4])
        if best is None or sc > best:
            best, bl = sc, v
    return bl


def solve_D1_omit(c, periods=range(2, 16), alphas=("AZ", "KA"), xs=range(1, 97)):
    """D1 with one ciphertext letter not carved: positions j >= x use key index j + 1."""
    n = len(c)
    j = np.arange(n)
    best = None
    for a, mode, p in itertools.product(alphas, MODES, periods):
        P_all = dec_table(c, L.ALPHS[a], mode)
        base_s, base_u, _ = climb(P_all, j % p, p)
        for x in xs:
            cls = (j + (j >= x)) % p
            sc, u, text = climb(P_all, cls, p, init=base_u)
            if best is None or sc > best[0]:
                best = (sc, a, mode, p, x, u, text)
    sc, a, mode, p, x, u, text = best
    rank, let = L.alph_arrays(L.ALPHS[a])
    full = np.concatenate([text[:x], [guess_letter(text, x)], text[x:]])
    return {"family": "D1", "score": per_letter(sc, n), "plaintext": L.to_str(text),
            "claim": {"family": "D1", "alphabet": a, "mode": mode, "keyword": L.to_str(let[u]), "omit_index": x,
                      "plaintext_full": L.to_str(full)}, "period": p}


def solve_D4_omit(c, d4_best, ms=range(4, 13), keep=6, xs=range(1, 97)):
    """D4 with one omitted ciphertext letter, around the best routes of the plain D4 search (98-letter route)."""
    n = len(c)
    j = np.arange(n)
    cl = d4_best["claim"]
    rts = {(tuple(w), cw): r for w, cw, r in routes(n + 1)}
    route = rts[(tuple(cl["route_widths"]), cl["route_clockwise"])]
    a, mode = cl["alphabet"], cl["mode"]
    P_all = dec_table(c, L.ALPHS[a], mode)
    best = None
    for m in ms:
        for x in xs:
            cls = route[j + (j >= x)] % m
            sc, u, text = climb(P_all, cls, m)
            if best is None or sc > best[0]:
                best = (sc, m, x, u, text)
    sc, m, x, u, text = best
    rank, let = L.alph_arrays(L.ALPHS[a])
    full = np.concatenate([text[:x], [guess_letter(text, x)], text[x:]])
    return {"family": "D4", "score": per_letter(sc, n), "plaintext": L.to_str(text),
            "claim": {"family": "D4", "alphabet": a, "mode": mode, "keyword": L.to_str(let[u]),
                      "route_widths": cl["route_widths"], "route_clockwise": cl["route_clockwise"], "omit_index": x,
                      "plaintext_full": L.to_str(full)}}
