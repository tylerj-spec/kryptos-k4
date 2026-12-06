#!/usr/bin/env python3
"""R132 primary implementation (PREREGISTRATION sections 1 and 4): in-place running key taken from a corpus document.

Model. The key letter at K4 position i (0-based) is T[o + i], where T is one corpus document read forward or
backward and o is the window offset (the 97-letter window lies inside the document). For each of 24 conventions
(operation VIG / VARB / BEAU; plain alphabet, cipher alphabet and key-letter numbering each AZ or KRYPTOS-keyed) the
24 published letters imply 24 key letters. This module counts, vectorised over every start in the corpus, how many of
them the text supplies:
  run 1 (positions 21-33, 13 letters) at every start s, run 2 (positions 63-73, 11 letters) at every start s, and the
  full window count r1[o + 21] + r2[o + 63].
Library module; reads nothing by itself."""
import numpy as np

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
ALPH = {"AZ": AZ, "KRY": KRY}
N = 97
POS = list(range(21, 34)) + list(range(63, 74))
R1, R2 = POS[:13], POS[13:]
CONVS = [(op, pa, ca, kn) for op in ("VIG", "VARB", "BEAU") for pa in ("AZ", "KRY") for ca in ("AZ", "KRY")
         for kn in ("AZ", "KRY")]
CNAMES = ["_".join(c) for c in CONVS]
DIRS = ("fwd", "rev")
T1, T2 = 12, 10          # registered run thresholds (of 13 and 11)


def implied(ct, crib, conv):
    """The 24 key letters the published letters imply under conv (crib = the 24 letters at POS)."""
    op, pa, ca, kn = conv
    P, C, K = ALPH[pa], ALPH[ca], ALPH[kn]
    out = []
    for j, i in enumerate(POS):
        x, y = P.index(crib[j]), C.index(ct[i])
        k = (y - x) % 26 if op == "VIG" else (x - y) % 26 if op == "VARB" else (y + x) % 26
        out.append(K[k])
    return "".join(out)


def encipher(pt, key, conv):
    """Full encipherment (used by the gate to build plants); key = 97 key letters."""
    op, pa, ca, kn = conv
    P, C, K = ALPH[pa], ALPH[ca], ALPH[kn]
    out = []
    for p, t in zip(pt, key):
        x, k = P.index(p), K.index(t)
        out.append(C[(x + k) % 26] if op == "VIG" else C[(x - k) % 26] if op == "VARB" else C[(k - x) % 26])
    return "".join(out)


class Corpus:
    """All documents concatenated, as codes 0-25, forward and with every document reversed in place."""

    def __init__(self, docs):
        self.ids = [d for d, _ in docs]
        lens = np.array([len(t) for _, t in docs], dtype=np.int64)
        self.starts = np.concatenate([[0], np.cumsum(lens)[:-1]])
        self.ends = self.starts + lens
        self.L = int(lens.sum())
        fwd = np.frombuffer("".join(t for _, t in docs).encode("ascii"), dtype=np.uint8) - 65
        rev = np.empty_like(fwd)
        for s, e in zip(self.starts, self.ends):      # each document reversed where it stands
            rev[s:e] = fwd[s:e][::-1]
        self.arr = {"fwd": fwd, "rev": rev}
        self._valid = {}

    def valid(self, span):
        """Mask over starts s (length L - span + 1) whose span s .. s+span-1 lies inside one document."""
        if span not in self._valid:
            m = np.ones(self.L - span + 1, dtype=bool)
            for e in self.ends[:-1]:
                m[max(0, e - span + 1):e] = False
            self._valid[span] = m
        return self._valid[span]

    def locate(self, g):
        d = int(np.searchsorted(self.starts, g, side="right") - 1)
        return d, int(g - self.starts[d])


def run_counts(arr, codes):
    n = len(arr) - len(codes) + 1
    c = np.zeros(n, dtype=np.uint8)
    for m, code in enumerate(codes):
        c += arr[m:m + n] == code
    return c


def window_counts(corpus, d, codes):
    """Run counts at every start and the full-window count w[o] = r1[o + 21] + r2[o + 63] (0 where the 97-letter
    window crosses a document end), for one direction and one 24-letter pattern given as codes 0-25."""
    arr = corpus.arr[d]
    r1 = run_counts(arr, codes[:13])
    r2 = run_counts(arr, codes[13:])
    nw = corpus.L - N + 1
    w = np.where(corpus.valid(N), r1[21:21 + nw] + r2[63:63 + nw], 0).astype(np.uint8)
    return r1, r2, w


def scan(corpus, ct, crib, convs=None, dirs=DIRS):
    """Every pattern (deduplicated over conventions) in every direction. Returns hits and summary statistics.
    Window offset o: the key at K4 position i is the document letter at direction-local index o + i."""
    convs = CONVS if convs is None else convs
    groups = {}
    for cv in convs:
        groups.setdefault(implied(ct, crib, cv), []).append("_".join(cv))
    v13, v11, v97 = corpus.valid(13), corpus.valid(11), corpus.valid(N)
    res = {"patterns": len(groups), "max_window": 0, "hist": {}, "windows": [], "run_hits": []}
    hist = np.zeros(25, dtype=np.int64)
    for d in dirs:
        arr = corpus.arr[d]
        for pat, names in groups.items():
            codes = np.frombuffer(pat.encode("ascii"), dtype=np.uint8) - 65
            r1, r2, wv = window_counts(corpus, d, codes)
            hist += np.bincount(wv[v97], minlength=25)[:25]
            res["max_window"] = max(res["max_window"], int(wv.max()))
            for g in np.nonzero(wv >= 23)[0]:
                doc, off = corpus.locate(int(g))
                mism = [j for j in range(24) if arr[g + POS[j]] != codes[j]]
                res["windows"].append({"dir": d, "doc": corpus.ids[doc], "offset": off, "count": int(wv[g]),
                                       "conventions": names, "mismatched_indices": mism})
            for run, rc, thr, valid in (("run1", r1, T1, v13), ("run2", r2, T2, v11)):
                for g in np.nonzero((rc >= thr) & valid)[0]:
                    doc, off = corpus.locate(int(g))
                    res["run_hits"].append({"dir": d, "doc": corpus.ids[doc], "start": off, "run": run,
                                            "count": int(rc[g]), "conventions": names})
    res["hist"] = {str(k): int(hist[k]) for k in range(25) if hist[k]}
    res["windows"].sort(key=lambda x: (x["dir"], x["doc"], x["offset"], x["conventions"]))
    res["run_hits"].sort(key=lambda x: (x["dir"], x["doc"], x["start"], x["run"], x["conventions"]))
    res["groups"] = {pat: names for pat, names in groups.items()}
    return res
