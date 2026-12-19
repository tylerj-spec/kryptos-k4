#!/usr/bin/env python3
"""One fixed supplemental S105 panel. Reads reviewer text; emits public inputs and separate truth."""
import argparse
import hashlib
import json
import random
from pathlib import Path

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
SEED = 202612190105


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def encode(pt, A, B, lag, s1, s2, constant, primer):
    ranks = {ch: i for i, ch in enumerate(A)}
    out = []
    for i, ch in enumerate(pt):
        key = primer[i] if i < lag else s2 * ranks[pt[i - lag]] + constant
        out.append(B[(s1 * ranks[ch] + key) % 26])
    return "".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--texts", required=True)
    ap.add_argument("--public", required=True)
    ap.add_argument("--truth", required=True)
    args = ap.parse_args()
    paragraphs = Path(args.texts).read_text().strip().split("\n\n")
    assert len(paragraphs) == 70
    plaintexts = ["".join(ch for ch in p.upper() if ch in AZ) for p in paragraphs]
    assert all(len(p) >= 97 for p in plaintexts)
    plaintexts = [p[:97] for p in plaintexts]
    assert len(set(plaintexts)) == 70
    rng = random.Random(SEED)
    public, truth = [], []

    def alphabet():
        return "".join(rng.sample(AZ, 26))

    def plant(pt, lag, s1, s2):
        A, B = alphabet(), alphabet()
        constant = rng.randrange(26)
        primer = [rng.randrange(26) for _ in range(lag)]
        ct = encode(pt, A, B, lag, s1, s2, constant, primer)
        return {"plaintext": pt, "A": A, "B": B, "L": lag,
                "s1": s1, "s2": s2, "c": constant, "primer": primer,
                "ciphertext": ct}

    def save(case, kind, B, lag, s1, s2, original=None, paragraph=None):
        ident = f"Q{len(public):03d}"
        solver_seed = int.from_bytes(hashlib.sha256(
            f"R105-AUDIT-20261219-SOLVER-{ident}".encode()).digest()[:8], "big")
        public.append({"id": ident, "ciphertext": case, "B": B, "L": lag,
                       "s1": s1, "s2": s2, "solver_seed": solver_seed})
        truth.append({"id": ident, "kind": kind, "original": original,
                      "paragraph_index": paragraph})

    for lag in range(1, 6):
        for j in range(10):
            sigma = 1 if j < 5 else -1
            s1 = rng.choice((-1, 1))
            s2 = -sigma * s1
            pindex = (lag - 1) * 10 + j
            p = plant(plaintexts[pindex], lag, s1, s2)
            save(p["ciphertext"], "M1", p["B"], lag, s1, s2, p, pindex)

    for k in range(30):
        lag = k % 5 + 1
        s1, s2 = rng.choice((-1, 1)), rng.choice((-1, 1))
        if k < 10:
            B = alphabet()
            ct = "".join(rng.choice(AZ) for _ in range(97))
            save(ct, "random_ciphertext", B, lag, s1, s2)
        else:
            pindex = 50 + k - 10
            p = plant(plaintexts[pindex], lag, s1, s2)
            if k < 20:
                B = alphabet()
                while B == p["B"]:
                    B = alphabet()
                save(p["ciphertext"], "wrong_B", B, lag, s1, s2, p, pindex)
            else:
                wrong_lag = rng.choice([v for v in range(1, 6) if v != lag])
                save(p["ciphertext"], "wrong_L", p["B"], wrong_lag, s1, s2, p, pindex)

    public_doc = {"schema": "r105-independent-panel-inputs-v1", "cases": public}
    out = Path(args.public)
    assert not out.exists() and not Path(args.truth).exists(), "One build only; do not overwrite"
    out.write_text(json.dumps(public_doc, indent=2) + "\n")
    truth_doc = {"schema": "r105-independent-panel-truth-v1", "plant_seed": SEED,
                 "texts_sha256": digest(args.texts), "inputs_sha256": digest(out), "cases": truth}
    Path(args.truth).write_text(json.dumps(truth_doc, indent=2) + "\n")
    print(json.dumps({"cases": len(public), "plaintext_paragraphs": len(plaintexts),
                      "inputs_sha256": digest(out), "truth_sha256": digest(args.truth),
                      "texts_sha256": digest(args.texts)}, indent=2))


if __name__ == "__main__":
    main()
