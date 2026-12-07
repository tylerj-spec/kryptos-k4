#!/usr/bin/env python3
"""P33 post-reveal contamination check (DESIGN 3, "an exact 20-gram overlap test, reported").

Reads an opened truth file (evaluate.py --write-truth) and the solver's development texts (R59's LM training letters
train.txt, rebuilt and sha-checked with r59/corpus/build_corpus.py, and the development pool), and reports every
acceptance challenge whose plaintext (or running-key text) shares at least one 20-letter string with them.
Ordinary English shares common 20-letter phrases across books (development set 3 vs R59's training text: 25 of 230
challenges, e.g. MADEANUNSUCCESSFULATTEMPT), so every 20-gram hit is listed, and a challenge is flagged CONTAMINATED
only when its shared letters form a run of at least RUN_FLAG = 40 consecutive letters (the same passage, not a common
phrase). Headline metrics are reported with and without flagged challenges. Standard library + numpy.

  python3 -I audit/p33/overlap_check.py OPENED_TRUTH.json OUT.json TEXT_OR_DIR [TEXT_OR_DIR ...]
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

K = 20
RUN_FLAG = 40


def letters(text):
    return re.sub(r"[^A-Z]", "", text.upper())


def gram_hashes(s):
    """64-bit polynomial hashes of every K-letter substring of s (letters A-Z)."""
    a = np.frombuffer(s.encode(), dtype=np.uint8).astype(np.uint64) - np.uint64(65)
    if len(a) < K:
        return np.zeros(0, dtype=np.uint64)
    h = np.zeros(len(a) - K + 1, dtype=np.uint64)
    with np.errstate(over="ignore"):
        for k in range(K):
            h = h * np.uint64(1000003) + a[k:len(a) - K + 1 + k] + np.uint64(1)
    return h


def main():
    truth = json.loads(Path(sys.argv[1]).read_text())
    files = []
    for arg in sys.argv[3:]:
        p = Path(arg)
        files += sorted(p.glob("*.txt")) if p.is_dir() else [p]
    pool = np.unique(np.concatenate([gram_hashes(letters(f.read_text(errors="replace"))) for f in files]))
    hits = []
    for rec in truth["truths"]:
        streams = {"plaintext": rec.get("plaintext_full") or rec.get("plaintext"),
                   "key_text": (rec.get("params") or {}).get("key_text")}
        for name, s in streams.items():
            if not s:
                continue
            h = gram_hashes(letters(s))
            i = np.searchsorted(pool, h)
            i[i >= len(pool)] = len(pool) - 1
            m = pool[i] == h
            n = int(m.sum())
            if n:
                run = best = 0
                for x in m:                       # longest run of consecutive shared K-grams -> shared letters
                    run = run + 1 if x else 0
                    best = max(best, run)
                longest = best + K - 1
                hits.append({"id": rec["id"], "family": rec["family"], "stream": name, "shared_20grams": n,
                             "longest_shared_run": longest, "contaminated": longest >= RUN_FLAG})
    flagged = sorted({h["id"] for h in hits if h["contaminated"]})
    out = {"schema": "p33-overlap-v1", "k": K, "run_flag": RUN_FLAG, "texts": [str(f) for f in files],
           "pool_grams": int(len(pool)), "challenges": len(truth["truths"]), "contaminated": flagged, "hits": hits}
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1) + "\n")
    print(f"{len(hits)} streams in {len({h['id'] for h in hits})} challenges share a {K}-gram with "
          f"{len(files)} development texts ({len(pool)} distinct {K}-grams); longest shared run "
          f"{max([h['longest_shared_run'] for h in hits], default=0)}; CONTAMINATED (run >= {RUN_FLAG}): {len(flagged)}")


if __name__ == "__main__":
    main()
