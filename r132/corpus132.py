#!/usr/bin/env python3
"""R132 corpus (PREREGISTRATION section 2). Generic English text only; reads no K4 file and no published letter.

Sources, all pinned by sha256 of the downloaded bytes:
  * the 20 Project Gutenberg books pinned by R59 (r59/corpus/build_corpus.py, BOOKS), body only;
  * Carter & Mace 1923 vol. I letters (r34/carter_az.txt, already in the repository);
  * the five NLTK corpora pinned by R59 (brown, webtext, inaugural, state_union, gutenberg), one document per member
    file; the four NLTK gutenberg members that duplicate full books above are skipped, as in R59.
Every document is reduced to the letters A-Z (upper-cased); Brown's word/tag tokens keep the word only.

Usage:
  python3 -I r132/corpus132.py fetch RAW_DIR        # download the pinned files (raw.githubusercontent.com)
  python3 -I r132/corpus132.py manifest RAW_DIR OUT # verify and write the per-document manifest (JSON)
Downloaded files are data: keep RAW_DIR outside the repository and run with python3 -I."""
import hashlib
import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "r59" / "corpus"))
import build_corpus as R59  # noqa: E402  (pinned lists and the Gutenberg body rule only)

CARTER = ROOT / "r34" / "carter_az.txt"
CARTER_SHA = "6761a5075869325f708e1d81f8bd0efeeab5aaaad43206e1551ed53243f13ee0"
NLTK_ORDER = ("brown", "webtext", "inaugural", "state_union", "gutenberg")


def letters(s):
    return "".join(c for c in s.upper() if "A" <= c <= "Z")


def documents(raw_dir):
    """[(doc_id, letters)] in a fixed order; verifies every pinned hash."""
    raw_dir = Path(raw_dir)
    docs = []
    for repo, _, h, _ in R59.BOOKS:
        raw = (raw_dir / "books" / f"{repo}.txt").read_bytes()
        if hashlib.sha256(raw).hexdigest() != h:
            raise SystemExit(f"hash mismatch: {repo}")
        docs.append((f"book:{repo}", R59.body_letters(raw)))
    craw = CARTER.read_bytes()
    if hashlib.sha256(craw).hexdigest() != CARTER_SHA:
        raise SystemExit("hash mismatch: carter")
    docs.append(("carter_mace_1923_vol1", letters(craw.decode("ascii"))))
    for name in NLTK_ORDER:
        zb = (raw_dir / "nltk" / f"{name}.zip").read_bytes()
        if hashlib.sha256(zb).hexdigest() != R59.NLTK[name]:
            raise SystemExit(f"hash mismatch: {name}.zip")
        z = zipfile.ZipFile(io.BytesIO(zb))
        for m in sorted(z.namelist()):
            base = m.rsplit("/", 1)[-1]
            if m.endswith("/") or base in ("README", "CONTENTS", "cats.txt", "cats.csv") or base in R59.NLTK_SKIP:
                continue
            txt = z.read(m).decode("latin-1")
            if name == "brown":
                txt = " ".join(tok.rsplit("/", 1)[0] for tok in txt.split())
            docs.append((f"nltk_{name}:{base}", letters(txt)))
    return docs


def manifest(docs):
    allsha = hashlib.sha256()
    rows = []
    for d, t in docs:
        allsha.update(d.encode() + b"\n" + t.encode() + b"\n")
        rows.append({"id": d, "letters": len(t), "sha256": hashlib.sha256(t.encode()).hexdigest()})
    return {"documents": len(rows), "letters": sum(r["letters"] for r in rows),
            "corpus_sha256": allsha.hexdigest(), "rows": rows}


def main():
    mode, raw_dir = sys.argv[1], Path(sys.argv[2])
    if mode == "fetch":
        (raw_dir / "books").mkdir(parents=True, exist_ok=True)
        (raw_dir / "nltk").mkdir(parents=True, exist_ok=True)
        for repo, f, h, _ in R59.BOOKS:
            p = raw_dir / "books" / f"{repo}.txt"
            if not p.exists():
                with urllib.request.urlopen(R59.BASE.format(repo=repo, file=f), timeout=60) as r:
                    p.write_bytes(r.read())
        for name in NLTK_ORDER:
            p = raw_dir / "nltk" / f"{name}.zip"
            if not p.exists():
                with urllib.request.urlopen(R59.NLTK_URL.format(name=name), timeout=120) as r:
                    p.write_bytes(r.read())
        documents(raw_dir)
        print("fetched and verified")
        return
    out = Path(sys.argv[3])
    m = manifest(documents(raw_dir))
    out.write_text(json.dumps(m, indent=1) + "\n")
    print(m["documents"], "documents,", m["letters"], "letters, corpus sha256", m["corpus_sha256"])


if __name__ == "__main__":
    main()
