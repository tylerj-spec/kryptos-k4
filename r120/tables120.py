#!/usr/bin/env python3
"""R120 Phase 0 (PREREGISTRATION section 1): quadgram tables with documented provenance.
Fetches (or reads from RAW_DIR) the 14 role-"train" books of r59/corpus/build_corpus.py, checks each pinned sha256,
keeps only the body (R59's body_letters rule), and builds:
  QP  plain quadgrams; QF  quadgrams after the registered fold (C,K,Q->K; W,V->V; Y,I,J->I; S,Z->S);
both as counts + 0.01 smoothing, log10, integer units of 1e-4 (R114's quad_table). Also writes the Tom Sawyer body
text (R59's dev_pt book, pinned hash) for Phase 1.
Usage: python3 -I r120/tables120.py RAW_DIR"""
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT / "r59/corpus")]
import build_corpus as BC  # noqa: E402

FOLD = {"C": "K", "Q": "K", "W": "V", "Y": "I", "J": "I", "Z": "S"}
DEV_BOOK = "The-Adventures-of-Tom-Sawyer_74"


def fold_text(t):
    return "".join(FOLD.get(c, c) for c in t)


def quad_table(text):
    x = np.frombuffer(text.encode("ascii"), dtype=np.uint8).astype(np.int64) - 65
    idx = ((x[:-3] * 26 + x[1:-2]) * 26 + x[2:-1]) * 26 + x[3:]
    cnt = np.bincount(idx, minlength=26 ** 4).astype(np.float64)
    lp = np.log10((cnt + 0.01) / (cnt.sum() + 0.01 * 26 ** 4))
    return np.round(lp * 10000).astype(np.int32)


def fetch(raw_dir, repo, f, h):
    p = raw_dir / f"{repo}.txt"
    if not p.exists():
        with urllib.request.urlopen(BC.BASE.format(repo=repo, file=f), timeout=60) as r:
            p.write_bytes(r.read())
    raw = p.read_bytes()
    if hashlib.sha256(raw).hexdigest() != h:
        raise SystemExit(f"REFUSED: hash mismatch for {repo}")
    return raw


def main():
    raw_dir = Path(sys.argv[1])
    raw_dir.mkdir(parents=True, exist_ok=True)
    manifest, parts = [], []
    for repo, f, h, role in BC.BOOKS:
        if role != "train":
            continue
        letters = BC.body_letters(fetch(raw_dir, repo, f, h))
        parts.append(letters)
        manifest.append({"repo": repo, "file": f, "sha256": h, "body_letters": len(letters)})
    if len(manifest) != 14:
        raise SystemExit("REFUSED: expected 14 train books")
    text = "".join(parts)
    qp, qf = quad_table(text), quad_table(fold_text(text))
    np.save(HERE / "data/QP.npy", qp)
    np.save(HERE / "data/QF.npy", qf)
    dev = [b for b in BC.BOOKS if b[0] == DEV_BOOK][0]
    raw = fetch(raw_dir, dev[0], dev[1], dev[2]).decode("utf-8", errors="replace").splitlines()
    s = next(i for i, l in enumerate(raw) if BC.START.search(l))
    e = next(i for i, l in enumerate(raw) if BC.END.search(l))
    (HERE / "data/dev_tom_sawyer_body.txt").write_text("\n".join(raw[s + 1:e]) + "\n")
    out = {"train_books": manifest, "train_letters": len(text), "fold": FOLD,
           "dev_book": {"repo": dev[0], "file": dev[1], "sha256": dev[2]},
           "sha256": {n: hashlib.sha256((HERE / "data" / n).read_bytes()).hexdigest()
                      for n in ("QP.npy", "QF.npy", "dev_tom_sawyer_body.txt")}}
    (HERE / "data/CORPUS_MANIFEST.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"train_letters": len(text), "sha256": out["sha256"]}))


if __name__ == "__main__":
    main()
