#!/usr/bin/env python3
"""R124 shared code (PREREGISTRATION sections 1-4): the frozen portfolio S123 (R123), masks U/G/H/J, window rules,
acceptance-book bodies and the full 20-cell search. Synthetic only: nothing here reads a K4 file."""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import json  # noqa: E402
import random  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "r122"), str(ROOT / "r120"), str(ROOT / "r59/corpus")]
import dev120 as D  # noqa: E402
import dev122_d4 as D4  # noqa: E402
import ortho122 as O  # noqa: E402
import build_corpus as BC  # noqa: E402

S, S2, C, R114, AK, M = D.S, D.S2, D.C, D.R114, D.AK, D.M
AZ = D.AZ
CLUE_WORDS = ("EASTNORTHEAST", "NORTHEAST", "BERLIN", "CLOCK")
NGRAM = 20
BOOKS = (
    ("The-Scarlet-Letter_33", "33.txt", "2341afcae7b06db1c80549fd700ddf10e8af12ca8e774c4747840a9ab8e81a14"),
    ("The-Red-Badge-of-Courage_73", "73.txt", "aadac535f76335db71afb196055b6f5ffedbd5257a8d2b9a49cbd7b3bf226ed0"),
    ("The-Wonderful-Wizard-of-Oz_55", "55.txt", "18274f31ae11aea07ea9b4f707998636c6f75d784c60d7e8fea0b4d5c2d77af6"),
)
H_OPS = frozenset({"O1", "O5", "O6", "O9", "O11", "O12", "O13"})
J_LIB = frozenset({"O5", "O6", "O8"})
D4_SHA = "a109fdb6cb0eb2f277e6261b339971782376496ef871ed40d572e79c14e0dab6"

QV = None
D4T = None


def load():
    global QV, D4T
    import hashlib
    QV = np.load(ROOT / "r122/data/QV.npy").astype(np.int64)
    qp = np.load(ROOT / "r120/data/QP.npy").astype(np.float64)
    D4T = D4.prob_mixture(qp, QV.astype(np.float64))
    if hashlib.sha256(D4T.astype(np.int64).tobytes()).hexdigest() != D4_SHA:
        raise SystemExit("REFUSED: D4 judge table does not match R122/R123")


# ---------- masks ----------
def j_word(w):
    w = O.respell_word(w, J_LIB)
    w = w.replace("SH", "SJ")
    if len(w) > 4 and w.endswith("ED"):
        w = w[:-2] + "T"
    return w


def form(toks, kind):
    if kind in ("U", "G"):
        return M.form(toks, kind)
    if kind == "H":
        return O.respell_tokens(toks, H_OPS)
    if kind == "J":
        return "".join(j_word(t) for t in toks if t != ".")
    raise ValueError(kind)


def window(rng, toks, kinds, reject=None):
    """R120's window rule for the given forms: a random start, extended until every form has 97 letters; skipped if any
    form contains a clue word, or if reject(forms) is true."""
    while True:
        s = rng.randrange(0, len(toks) - 200)
        e = s
        while e < len(toks) and min(len(form(toks[s:e], k)) for k in kinds) < 97:
            e += 1
        forms = {k: form(toks[s:e], k)[:97] for k in kinds}
        if not all(len(v) == 97 for v in forms.values()):
            continue
        if any(w in v for v in forms.values() for w in CLUE_WORDS):
            continue
        if reject is not None and reject(forms):
            continue
        return forms


def cipher_params(rng, sig, L):
    s1, s2 = rng.choice([sp for sp in R114.SIGN_PAIRS if -sp[0] * sp[1] == sig])
    A = "".join(rng.sample(AZ, 26))
    c = rng.randrange(26)
    primer = [rng.randrange(26) for _ in range(L)]
    return s1, s2, A, c, primer


def encrypt(pt, b, L, s1, s2, A, c, primer):
    return AK.encrypt(pt, A, C.B_LIST[b], "A", L, s1, s2, c, primer)


# ---------- texts ----------
def book_tokens(repo, f, h):
    import hashlib
    raw = (HERE / f"data/{repo}.{f}").read_bytes()
    if hashlib.sha256(raw).hexdigest() != h:
        raise SystemExit(f"REFUSED: hash mismatch for {repo}")
    lines = raw.decode("utf-8", errors="replace").splitlines()
    s = next(i for i, l in enumerate(lines) if BC.START.search(l))
    e = next(i for i, l in enumerate(lines) if BC.END.search(l))
    return M.tokens("\n".join(lines[s + 1:e]))


def used_grams():
    """20-letter runs of every R120 and R123 plant plaintext (the freshness rule for development windows)."""
    pts = [p["pt"] for p in D.plants()]
    pts += [r["pt"] for r in json.loads((ROOT / "r123/dev/RESULTS.json").read_text())["rows"]]
    return {p[i:i + NGRAM] for p in pts for i in range(len(p) - NGRAM + 1)}


def shares(forms, grams):
    return any(v[i:i + NGRAM] in grams for v in forms.values() for i in range(len(v) - NGRAM + 1))


# ---------- S123 ----------
def judge(text):
    return int(S2.score_rows(D4T, np.array([[AZ.index(ch) for ch in text]]))[0]) / S2.SCALE


def _rec(ct, o, B, L, s1, s2, pt):
    ok, _ = R114.witness(ct, o["plaintext"], o["A"], B, L, s1, s2, o["c"])
    r = {"plaintext": o["plaintext"], "witness_ok": ok, "own_score": o["score"], "d4": judge(o["plaintext"])}
    if pt is not None:
        r["letters"] = sum(a == b for a, b in zip(o["plaintext"], pt))
    return r


def solve_at(ct, b, L, s1, s2, rng_a, rng_b, pt=None, trace_a=None, trace_b=None):
    """S123 at one cell: A = S105, B = S120 under QV (10 x 6, no polish); pick the witnessed output with the higher D4
    score, ties to A."""
    B = C.B_LIST[b]
    oa = S.solve(ct, B, L, s1, s2, rng_a, trace=trace_a)
    ob = S2.solve(ct, B, L, s1, s2, rng_b, QV, k3=10, r4=6, do_polish=False, trace=trace_b)
    ra, rb = _rec(ct, oa, B, L, s1, s2, pt), _rec(ct, ob, B, L, s1, s2, pt)
    cands = [k for k, r in (("A", ra), ("B", rb)) if r["witness_ok"]]
    pick = max(cands, key=lambda k: ((ra if k == "A" else rb)["d4"], k == "A")) if cands else None
    return {"srchA": ra, "srchB": rb, "pick": pick,
            "score": None if pick is None else (ra if pick == "A" else rb)["d4"]}


def full_search(ct, seed_a, seed_b, pt=None):
    """S123 on all 20 R111 cells with the representative sign pair per sigma; returns T, the top cell and per-cell
    rows (plaintexts kept)."""
    rng_a, rng_b = random.Random(seed_a), random.Random(seed_b)
    rows = []
    for b, L, sig in C.CELLS:
        s1, s2 = C.SIGMA_CELLS[sig]
        o = solve_at(ct, b, L, s1, s2, rng_a, rng_b, pt=pt)
        rows.append({"B": b, "L": L, "sigma": sig, **o})
    valid = [r for r in rows if r["pick"] is not None]
    top = max(valid, key=lambda r: r["score"]) if valid else None
    out = {"T": None if top is None else top["score"],
           "top_cell": None if top is None else [top["B"], top["L"], top["sigma"]], "cells": rows,
           "witness_failures": sum(not r[k]["witness_ok"] for r in rows for k in ("srchA", "srchB"))}
    if pt is not None and top is not None:
        out["top_letters"] = top["srch" + top["pick"]]["letters"]
    return out
