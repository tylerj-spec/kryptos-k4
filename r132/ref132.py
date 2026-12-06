#!/usr/bin/env python3
"""R132 reference implementation (PREREGISTRATION section 4), written independently of rk132.py.

* Implied key letters are found by brute force: for each published letter, the one key letter (of 26) whose
  encipherment of the plaintext letter gives the ciphertext letter (it must be unique).
* The corpus is a Python string with '|' between documents (so no match can cross a document); the backward direction
  reverses each document separately.
* Run hits with at most one mismatch are found by the pigeonhole rule: such a hit contains one half of the run exactly,
  so every exact occurrence of either half (str.find) is a candidate, verified letter by letter.
* Full-window hits (>= 23 of 24) are the pairs of run hits 42 apart whose 97-letter window lies inside the document.
Library module; reads nothing by itself."""

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KRY = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
ALPH = {"AZ": AZ, "KRY": KRY}
N = 97
POS = list(range(21, 34)) + list(range(63, 74))
OPS = ("VIG", "VARB", "BEAU")
CONVS = [(op, pa, ca, kn) for op in OPS for pa in ("AZ", "KRY") for ca in ("AZ", "KRY") for kn in ("AZ", "KRY")]
SEP = "|"


def enc_letter(p, t, conv):
    """Tableau lookup: row = key number, column = plaintext number, entry read in the cipher alphabet."""
    op, pa, ca, kn = conv
    row, col = ALPH[kn].index(t), ALPH[pa].index(p)
    shift = {"VIG": row + col, "VARB": col - row, "BEAU": row - col}[op]
    return ALPH[ca][shift % 26]


def implied(ct, crib, conv):
    out = []
    for j, i in enumerate(POS):
        cands = [t for t in AZ if enc_letter(crib[j], t, conv) == ct[i]]
        assert len(cands) == 1, (conv, j, cands)
        out.append(cands[0])
    return "".join(out)


class TextCorpus:
    def __init__(self, docs):
        self.ids = [d for d, _ in docs]
        self.texts = [t for _, t in docs]
        self.s = {"fwd": SEP.join(self.texts), "rev": SEP.join(t[::-1] for t in self.texts)}
        self.base = []
        b = 0
        for t in self.texts:
            self.base.append(b)
            b += len(t) + 1

    def doc_of(self, g):
        lo, hi = 0, len(self.base) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.base[mid] <= g:
                lo = mid
            else:
                hi = mid - 1
        return lo, g - self.base[lo]


def find_all(s, pat):
    out, i = [], s.find(pat)
    while i >= 0:
        out.append(i)
        i = s.find(pat, i + 1)
    return out


def near(s, pat, thr):
    """Starts g where s[g:g+len(pat)] has no separator and >= thr letters equal to pat (thr >= len(pat) - 1)."""
    h = len(pat) // 2
    cands = set(find_all(s, pat[:h])) | {g - h for g in find_all(s, pat[h:]) if g - h >= 0}
    out = {}
    for g in cands:
        seg = s[g:g + len(pat)]
        if len(seg) == len(pat) and SEP not in seg:
            m = sum(a == b for a, b in zip(seg, pat))
            if m >= thr:
                out[g] = m
    return out


def scan(tc, ct, crib, convs=None, dirs=("fwd", "rev")):
    convs = CONVS if convs is None else convs
    groups = {}
    for cv in convs:
        groups.setdefault(implied(ct, crib, cv), []).append("_".join(cv))
    runs, windows = [], []
    for d in dirs:
        s = tc.s[d]
        for pat, names in groups.items():
            h1 = near(s, pat[:13], 12)
            h2 = near(s, pat[13:], 10)
            for run, hits in (("run1", h1), ("run2", h2)):
                for g, m in hits.items():
                    doc, off = tc.doc_of(g)
                    runs.append({"dir": d, "doc": tc.ids[doc], "start": off, "run": run, "count": m,
                                 "conventions": names})
            for g1, m1 in h1.items():
                if g1 + 42 in h2 and m1 + h2[g1 + 42] >= 23:
                    doc, off1 = tc.doc_of(g1)
                    o = off1 - 21
                    if o >= 0 and o + N <= len(tc.texts[doc]):
                        text = tc.s[d][tc.base[doc] + o: tc.base[doc] + o + N]
                        mism = [j for j in range(24) if text[POS[j]] != pat[j]]
                        windows.append({"dir": d, "doc": tc.ids[doc], "offset": o, "count": m1 + h2[g1 + 42],
                                        "conventions": names, "mismatched_indices": mism})
    windows.sort(key=lambda x: (x["dir"], x["doc"], x["offset"], x["conventions"]))
    runs.sort(key=lambda x: (x["dir"], x["doc"], x["start"], x["run"], x["conventions"]))
    return {"patterns": len(groups), "windows": windows, "run_hits": runs, "groups": groups}


def window_count(tc, d, doc, off, pat):
    t = tc.texts[doc] if d == "fwd" else tc.texts[doc][::-1]
    return sum(t[off + i] == pat[j] for j, i in enumerate(POS))
