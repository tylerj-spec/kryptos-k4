#!/usr/bin/env python3
"""R124 Phase 0 (PREREGISTRATION section 4): fetch the three acceptance books from GITenberg, check the pinned
sha256, store the raw files in r124/data/ and write a manifest (body token and letter counts). Reads no window and
solves nothing.
Usage: python3 -I r124/books124.py"""
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import s123 as X  # noqa: E402


def main():
    d = HERE / "data"
    d.mkdir(exist_ok=True)
    man = []
    for repo, f, h in X.BOOKS:
        p = d / f"{repo}.{f}"
        if not p.exists():
            with urllib.request.urlopen(X.BC.BASE.format(repo=repo, file=f), timeout=60) as r:
                p.write_bytes(r.read())
        if hashlib.sha256(p.read_bytes()).hexdigest() != h:
            raise SystemExit(f"REFUSED: hash mismatch for {repo}")
        toks = X.book_tokens(repo, f, h)
        man.append({"repo": repo, "file": f, "sha256": h, "tokens": len(toks),
                    "letters": sum(len(t) for t in toks if t != ".")})
    (d / "BOOKS_MANIFEST.json").write_text(json.dumps({"books": man}, indent=1) + "\n")
    print(json.dumps(man))


if __name__ == "__main__":
    main()
