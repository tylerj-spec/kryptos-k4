#!/usr/bin/env python3
"""P35 input builder (draft). Writes the one challenges.json the frozen P33 solver will read: K4's 97 letters plus
N_SHUF letter-preserving shuffles of them, nothing else. Reads only the ciphertext file it is given; refuses unless
its 97 letters hash to EXPECTED_SHA256. No published letter, position or earlier K4 output is read or written.

  python3 -I audit/p35/claude_review_20261219/make_inputs35.py r34/k4_ciphertext.txt OUT_DIR

The "menu" field is a compatibility field only: run_frozen.py refuses any challenges file whose menu differs from
the frozen one. It says nothing about how the inputs were made.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

EXPECTED_SHA256 = "eea813570c7f1fd3b34674e47b5c3da8948026f5cefee612a0b38ffaa515ceab"   # r53/frozen, 97 letters
SEED_LABEL = b"P35-exploratory K4 shuffles v1"
N_SHUF = 200
MENU = "p33-dev-menu-2"


def letters(path):
    s = "".join(ch for ch in Path(path).read_text() if ch.isalpha()).upper()
    if len(s) != 97 or not s.isascii():
        raise SystemExit(f"refusing: expected 97 ASCII letters, got {len(s)}")
    return s


def build(ct, expected=EXPECTED_SHA256, n_shuf=N_SHUF):
    h = hashlib.sha256(ct.encode("ascii")).hexdigest()
    if h != expected:
        raise SystemExit(f"refusing: ciphertext sha256 {h} != {expected}")
    rng = random.Random(int(hashlib.sha256(SEED_LABEL).hexdigest(), 16))
    items = [{"id": "K4", "ciphertext": ct}]
    seen = {ct}
    while len(items) < n_shuf + 1:
        x = list(ct)
        rng.shuffle(x)
        s = "".join(x)
        if s not in seen:
            seen.add(s)
            items.append({"id": f"S{len(items):03d}", "ciphertext": s})
    return {"schema": "p35-inputs-v1", "menu": MENU, "ciphertext_sha256": h,
            "seed_label": SEED_LABEL.decode(), "n_shuffles": n_shuf, "challenges": items}


def main():
    doc = build(letters(sys.argv[1]))
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    p = out / "challenges.json"
    if p.exists():
        raise SystemExit("refusing to overwrite challenges.json")
    p.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(p, hashlib.sha256(p.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
