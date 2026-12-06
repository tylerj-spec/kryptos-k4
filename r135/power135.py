#!/usr/bin/env python3
"""R135 chance expectations (PREREGISTRATION section 3). Desk arithmetic only: it reads the two registered corpus
manifests (document lengths) and uses the 24 published positions' letter groups (the public clue words EASTNORTHEAST
and BERLINCLOCK). It reads no K4 file.

Null: K4's ciphertext letters independent and uniform; in mode CA the key values are treated as uniform too.
  mode PA (labels = published letters, values uniform): P(V = 0) = (26)_G / 26^24, G = number of letter groups;
      P(V1 = 0) <= sum over removed position j of P(the other 23 consistent).
  mode CA (labels and values both uniform): P(V = 0) = sum_k S(24, k) ((26)_k / 26^24)^2; P(V1 = 0) <= 24 x the same
      for 23 positions.
Usage: python3 -I r135/power135.py"""
import json
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFESTS = ("r132/data/CORPUS_MANIFEST.json", "r134/data/CORPUS_MANIFEST.json")
WORDS = "EASTNORTHEAST" + "BERLINCLOCK"          # positions 21-33 and 63-73
N, NUMBERINGS, ALPHABETS, OPCLASSES, DIRECTIONS = 97, 2, 7, 2, 2


def falling(n, k):
    r = 1
    for i in range(k):
        r *= n - i
    return r


@lru_cache(None)
def stirling2(n, k):
    if n == k:
        return 1
    if k == 0 or k > n:
        return 0
    return k * stirling2(n - 1, k) + stirling2(n - 1, k - 1)


def both_uniform(n):
    return sum(Fraction(stirling2(n, k) * falling(26, k) ** 2, 26 ** (2 * n)) for k in range(1, 27))


def main():
    starts = docs = letters = 0
    for rel in MANIFESTS:
        for row in json.loads((ROOT / rel).read_text())["rows"]:
            docs += 1
            letters += row["letters"]
            starts += max(0, row["letters"] - (N - 1))
    settings = starts * DIRECTIONS * NUMBERINGS * ALPHABETS * OPCLASSES
    cnt = Counter(WORDS)
    g, n = len(cnt), len(WORDS)
    pa_exact = Fraction(falling(26, g), 26 ** n)
    pa_drop = sum(Fraction(falling(26, g - (cnt[w] == 1)), 26 ** (n - 1)) for w in WORDS)
    ca_exact, ca_drop = both_uniform(n), n * both_uniform(n - 1)
    out = {"documents": docs, "letters": letters, "window_starts_per_direction": starts, "settings_per_mode": settings,
           "groups": g, "singleton_groups": sum(1 for v in cnt.values() if v == 1),
           "per_setting": {"PA_EXACT": float(pa_exact), "PA_DROP_bound": float(pa_drop),
                           "CA_EXACT": float(ca_exact), "CA_DROP_bound": float(ca_drop)},
           "expected": {"PA_EXACT": float(pa_exact * settings), "PA_DROP_bound": float(pa_drop * settings),
                        "CA_EXACT": float(ca_exact * settings), "CA_DROP_bound": float(ca_drop * settings)}}
    out["decided"] = {k: v <= 0.01 for k, v in out["expected"].items()}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
