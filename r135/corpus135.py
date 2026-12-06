#!/usr/bin/env python3
"""R135 corpus (PREREGISTRATION section 2): R132's 666 documents and R134's 24 documents, loaded by their own
loaders (r132/corpus132.py, r134/corpus134.py) unchanged, each verified byte for byte against its registered manifest,
and concatenated in that order (690 documents, 33,816,697 letters). Reads no K4 file and no published letter.

The kernel reads a binary file written outside the repository:
  b"R135CORP" | int64 ndocs (little endian) | int64 len[ndocs] | the letters A-Z of every document, concatenated.
Library module; also usable as
  python3 -I r135/corpus135.py RAW132 RAW134 OUT.bin   # verify both corpora and write the binary file"""
import hashlib
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "r132"))
import corpus132 as C132  # noqa: E402

sys.path.insert(0, str(ROOT / "r134"))
import corpus134 as C134  # noqa: E402

MAN132 = ROOT / "r132" / "data" / "CORPUS_MANIFEST.json"
MAN134 = ROOT / "r134" / "data" / "CORPUS_MANIFEST.json"
N_DOCS, N_LETTERS = 690, 33_816_697
MAGIC = b"R135CORP"


def load(raw132, raw134):
    """[(doc_id, letters)] for the 690 documents, or SystemExit if either corpus differs from its manifest."""
    d1 = C132.documents(raw132)
    m1 = C132.manifest(d1)
    if json.dumps(m1, indent=1) + "\n" != MAN132.read_text():
        raise SystemExit("R132 corpus differs from its registered manifest")
    d2 = C134.documents(raw134)
    m2 = C134.manifest(d2)
    if json.dumps(m2, indent=1) + "\n" != MAN134.read_text():
        raise SystemExit("R134 corpus differs from its registered manifest")
    docs = d1 + d2
    if len(docs) != N_DOCS or sum(len(t) for _, t in docs) != N_LETTERS:
        raise SystemExit("combined corpus size differs from the registration")
    if len({d for d, _ in docs}) != N_DOCS:
        raise SystemExit("duplicate document ids")
    for d, t in docs:
        if len(t) < 97 or not t.isascii() or not t.isalpha() or not t.isupper():
            raise SystemExit(f"document {d} is not at least 97 letters A-Z")
    return docs


def summary(docs):
    """Counts and the sha256 of the concatenation, in the manifests' convention (id + newline + letters + newline)."""
    h = hashlib.sha256()
    for d, t in docs:
        h.update(d.encode() + b"\n" + t.encode() + b"\n")
    return {"documents": len(docs), "letters": sum(len(t) for _, t in docs), "corpus_sha256": h.hexdigest(),
            "window_starts_per_direction": sum(len(t) - 96 for _, t in docs)}


def to_bytes(texts):
    out = [MAGIC, struct.pack("<q", len(texts))]
    out += [struct.pack("<q", len(t)) for t in texts]
    out += [t.encode("ascii") for t in texts]
    return b"".join(out)


def write_bin(texts, path):
    """Write the kernel's corpus file; return its sha256."""
    b = to_bytes(texts)
    Path(path).write_bytes(b)
    return hashlib.sha256(b).hexdigest()


def read_bin(path):
    """(lengths, letters as bytes) from a corpus file."""
    b = Path(path).read_bytes()
    if b[:8] != MAGIC:
        raise SystemExit("bad corpus header")
    nd = struct.unpack("<q", b[8:16])[0]
    lens = list(struct.unpack(f"<{nd}q", b[16:16 + 8 * nd]))
    text = b[16 + 8 * nd:]
    if len(text) != sum(lens):
        raise SystemExit("corpus length mismatch")
    return lens, text


def main():
    raw132, raw134, out = (Path(x) for x in sys.argv[1:4])
    docs = load(raw132, raw134)
    s = summary(docs)
    s["bin_sha256"] = write_bin([t for _, t in docs], out)
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    main()
