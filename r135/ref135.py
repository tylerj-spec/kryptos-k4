#!/usr/bin/env python3
"""R135 reference implementation (PREREGISTRATION section 4). It shares no code with the C kernel: values come straight
from the definitions, and V, every inv_j and V1 come from an explicit comparison of every pair of checked positions,
vectorised over all window starts of a set of documents.

Definitions (PREREGISTRATION section 1):
  mode PA (plaintext alphabet free, alphabet A = the fixed cipher alphabet):
      y_j = A^-1(c_j) - s*k_j, s = +1 for "VIG|BEAU", -1 for "VARB"; bijective letters: the published letters p_j.
  mode CA (cipher alphabet free, alphabet A = the fixed plaintext alphabet):
      z_j = A^-1(p_j) + s*k_j, s = +1 for "VIG", -1 for "BEAU|VARB"; bijective letters: the ciphertext letters c_j.
  A pair of checked positions violates the bijection when (values equal) != (letters equal).
  V = the number of violating pairs; inv_j = the violating pairs involving j; V1 = min_j (V - inv_j) = V - max_j inv_j.
  k = the key letter's rank in AZ or KRY; the key at position i of a window starting at o is T[o + i], T a document
  read forward or reversed; the 97-letter window lies inside the document.
Output convention (identical to the kernel's): settings count, V and V1 histograms, and hit tuples
  (EXACT|DROP, doc, fwd|rev, AZ|KRY, alphabet, operation class, offset, V, V1, drops), all as strings, where drops lists
  the j with inv_j = V when V > 0 and V1 = 0.
Library module; reads nothing by itself."""
import multiprocessing
from collections import Counter

import numpy as np

N = 97
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
ALNAMES = ["AZ", "KRY", "PALP", "ABSP", "ACAKRY", "ACAPAL", "ACAABS"]
ALPHS = [AZ, KRY, "PALIMSETBCDFGHJKNOQRUVWXYZ", "ABSCIDEFGHJKLMNOPQRTUVWXYZ", "KAHUOFNPDLXRBIVSGQTEMZYCJW",
         "ACOZEJWIFRLDQMGUPBNYSHVTKX", "ADJOUZBEKPVCGMRXIHNTYSFLQW"]
NUMBERINGS = {"AZ": AZ, "KRY": KRY}
OPS = {"PA": ("VIG|BEAU", "VARB"), "CA": ("VIG", "BEAU|VARB")}
SIGNS = (1, -1)
CHUNK = 1_000_000


def setup(mode, ct, want):
    """Checked positions, the letters that must be bijective with the values, and A^-1 of the other side's letter."""
    if mode not in OPS or len(ct) != N or len(want) != N:
        raise ValueError("bad input")
    pos = [i for i in range(N) if want[i] != "?"]
    if mode == "PA":
        labels = [want[i] for i in pos]
        other = [ct[i] for i in pos]
    else:
        labels = [ct[i] for i in pos]
        other = [want[i] for i in pos]
    base = {a: [alph.index(ch) for ch in other] for a, alph in zip(ALNAMES, ALPHS)}
    return pos, labels, base


def key_numbers(text, direction, numbering):
    """Key numbers of one document (bytes A-Z) in one direction."""
    t = np.zeros(256, dtype=np.int16)
    for i, ch in enumerate(NUMBERINGS[numbering]):
        t[ord(ch)] = i
    arr = np.frombuffer(text, dtype=np.uint8)
    if direction == "rev":
        arr = arr[::-1]
    return t[arr]


def scan_docs(mode, ct, want, lens, text, doc_ids):
    """Reference scan of the documents doc_ids (global indices). Returns settings, histograms and hit tuples."""
    pos, labels, base = setup(mode, ct, want)
    n = len(pos)
    same = [[labels[x] == labels[y] for y in range(n)] for x in range(n)]
    starts_doc = np.concatenate([[0], np.cumsum(lens)]).astype(np.int64)
    total, hv, hv1, hits = 0, Counter(), Counter(), []
    for d in doc_ids:
        doc_text = text[int(starts_doc[d]):int(starts_doc[d + 1])]
        nst = len(doc_text) - N + 1
        if nst <= 0:
            continue
        for direction in ("fwd", "rev"):
            for numbering in ("AZ", "KRY"):
                codes = key_numbers(doc_text, direction, numbering)
                for c0 in range(0, nst, CHUNK):
                    starts = np.arange(c0, min(nst, c0 + CHUNK))
                    keys = [codes[starts + p] for p in pos]
                    for a in ALNAMES:
                        for oi, s in enumerate(SIGNS):
                            if mode == "PA":
                                vals = [((base[a][j] - s * keys[j]) % 26).astype(np.uint8) for j in range(n)]
                            else:
                                vals = [((base[a][j] + s * keys[j]) % 26).astype(np.uint8) for j in range(n)]
                            m = len(starts)
                            V = np.zeros(m, dtype=np.int32)
                            inv = np.zeros((n, m), dtype=np.int16)
                            for x in range(n):
                                for y in range(x + 1, n):
                                    eq = vals[x] == vals[y]
                                    viol = ~eq if same[x][y] else eq
                                    V += viol
                                    inv[x] += viol
                                    inv[y] += viol
                            V1 = V - inv.max(axis=0) if n else V
                            total += m
                            hv.update({int(k): int(c) for k, c in enumerate(np.bincount(V)) if c})
                            hv1.update({int(k): int(c) for k, c in enumerate(np.bincount(V1)) if c})
                            for k in np.nonzero((V == 0) | (V1 == 0))[0]:
                                v = int(V[k])
                                drops = [j for j in range(n) if v > 0 and int(inv[j][k]) == v]
                                hits.append(("EXACT" if v == 0 else "DROP", str(d), direction, numbering, a,
                                             OPS[mode][oi], str(int(starts[k])), str(v), str(int(V1[k])),
                                             ",".join(str(j) for j in drops)))
    return {"settings": total, "hist_V": dict(hv), "hist_V1": dict(hv1), "hits": sorted(hits)}


def merge(parts):
    total, hv, hv1, hits = 0, Counter(), Counter(), []
    for r in parts:
        total += r["settings"]
        hv.update(r["hist_V"])
        hv1.update(r["hist_V1"])
        hits += r["hits"]
    return {"settings": total, "hist_V": {k: hv[k] for k in sorted(hv)}, "hist_V1": {k: hv1[k] for k in sorted(hv1)},
            "hits": sorted(hits)}


def balance(lens, doc_ids, workers):
    """Longest-first assignment of documents to workers by letter count (results do not depend on it)."""
    groups, load = [[] for _ in range(workers)], [0] * workers
    for d in sorted(doc_ids, key=lambda d: -lens[d]):
        w = load.index(min(load))
        groups[w].append(d)
        load[w] += lens[d]
    return [sorted(g) for g in groups if g]


_SHARED = {}


def _work(args):
    mode, ct, want, ids = args
    return scan_docs(mode, ct, want, _SHARED["lens"], _SHARED["text"], ids)


def scan(mode, ct, want, lens, text, doc_ids=None, workers=4):
    """Reference scan of doc_ids (default: every document), split over forked worker processes."""
    doc_ids = list(range(len(lens))) if doc_ids is None else list(doc_ids)
    _SHARED["lens"], _SHARED["text"] = list(lens), text
    groups = balance(lens, doc_ids, workers)
    if workers == 1 or len(groups) == 1:
        return merge([scan_docs(mode, ct, want, lens, text, g) for g in groups])
    with multiprocessing.get_context("fork").Pool(len(groups)) as pool:
        return merge(pool.map(_work, [(mode, ct, want, g) for g in groups]))
