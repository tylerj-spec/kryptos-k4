#!/usr/bin/env python3
"""R122 Phase 0 (PREREGISTRATION section 2): the pooled spelling-variant quadgram table QV.
The 14 R59 train books (pinned sha256) are read from RAW_DIR (fetched by r120/tables120.py; re-fetched if absent), their
bodies tokenized (r118/masks118.py), the word sequence cut into 25 equal blocks; block 0 stays standard and block i
(1-24) is respelled by its own random operation subset (seed 1220901; each op with probability 0.5; never empty and
never R118's G set O1-O10). Writes r122/data/QV.npy and r122/data/QV_MANIFEST.json.
Usage: python3 -I r122/tables122.py RAW_DIR"""
import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "r120"), str(ROOT / "r118"), str(ROOT / "r59/corpus")]
import ortho122 as O  # noqa: E402
import tables120 as T0  # noqa: E402
import masks118 as M  # noqa: E402
import build_corpus as BC  # noqa: E402

SEED = 1220901


def body_text(raw):
    lines = raw.decode("utf-8", errors="replace").splitlines()
    s = next(i for i, l in enumerate(lines) if BC.START.search(l))
    e = next(i for i, l in enumerate(lines) if BC.END.search(l))
    return "\n".join(lines[s + 1:e])


def main():
    raw_dir = Path(sys.argv[1])
    raw_dir.mkdir(parents=True, exist_ok=True)
    toks, books = [], []
    for repo, f, h, role in BC.BOOKS:
        if role != "train":
            continue
        t = M.tokens(body_text(T0.fetch(raw_dir, repo, f, h)))
        toks += t
        books.append({"repo": repo, "sha256": h, "tokens": len(t)})
    if len(books) != 14:
        raise SystemExit("REFUSED: expected 14 train books")
    rng = random.Random(SEED)
    n = len(toks)
    cuts = [n * i // 25 for i in range(26)]
    subsets, parts = [], []
    for b in range(25):
        block = toks[cuts[b]:cuts[b + 1]]
        if b == 0:
            sub = frozenset()
        else:
            while True:
                sub = frozenset(k for k in O.ORDER if rng.random() < 0.5)
                if sub and sub != O.G10:
                    break
        subsets.append(sorted(sub, key=O.ORDER.index))
        parts.append(O.respell_tokens(block, sub))
    text = "".join(parts)
    qv = T0.quad_table(text)
    (HERE / "data").mkdir(exist_ok=True)
    np.save(HERE / "data/QV.npy", qv)
    out = {"books": books, "tokens": n, "letters": len(text), "seed": SEED, "block_subsets": subsets,
           "QV_sha256": hashlib.sha256((HERE / "data/QV.npy").read_bytes()).hexdigest()}
    (HERE / "data/QV_MANIFEST.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"tokens": n, "letters": len(text), "QV_sha256": out["QV_sha256"]}))


if __name__ == "__main__":
    main()
