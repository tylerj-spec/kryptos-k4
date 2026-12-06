#!/usr/bin/env python3
"""R133 books: fetch the six books pinned in r133/data/BOOKS.json and load their letter streams with R59's body rule.

Usage: python3 -I r133/books133.py fetch RAW_DIR"""
import hashlib
import importlib.util
import json
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SPEC = json.loads((HERE / "data/BOOKS.json").read_text())


def _body_rule():
    spec = importlib.util.spec_from_file_location("r59_build_corpus", ROOT / "r59/corpus/build_corpus.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.body_letters


def fetch(raw_dir):
    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)
    for b in SPEC["books"]:
        p = raw_dir / b["file"]
        if not p.exists():
            url = SPEC["source"].format(repo=b["repo"], file=b["file"])
            with urllib.request.urlopen(url, timeout=120) as r:
                p.write_bytes(r.read())
        if hashlib.sha256(p.read_bytes()).hexdigest() != b["raw_sha256"]:
            raise SystemExit(f"raw sha256 mismatch: {b['file']}")


def load(raw_dir):
    """Returns ({role: [letter streams in BOOKS.json order]}, G0 record). Raises on any hash mismatch."""
    body = _body_rule()
    texts, rec = {"A": [], "B": [], "KEY": []}, []
    for b in SPEC["books"]:
        raw = (Path(raw_dir) / b["file"]).read_bytes()
        t = body(raw)
        ok = (hashlib.sha256(raw).hexdigest() == b["raw_sha256"] and len(t) == b["letters"]
              and hashlib.sha256(t.encode()).hexdigest() == b["letters_sha256"])
        rec.append({"file": b["file"], "role": b["role"], "letters": len(t), "match": ok})
        texts[b["role"]].append(t)
    return texts, {"pass": all(r["match"] for r in rec), "books": rec}


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "fetch":
        raise SystemExit(__doc__)
    fetch(sys.argv[2])
    print("R133 books: 6 raw files match r133/data/BOOKS.json")
