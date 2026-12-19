#!/usr/bin/env python3
"""Explicit synthetic counterexample to an unrestricted unique-English claim for F=A."""
import hashlib
import itertools
import json
import random
from pathlib import Path

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
TEXT = ("HE SAT BESIDE AN OLD OAK AND READ A BRIEF NOTE AS RAIN DRIPPED FROM ITS LEAVES "
        "INTO A DAMP GRASSY LANE BESIDE A SMALL POND")


def encode(pt, A, B, lag, s1, s2, constant, primer):
    return "".join(B[(s1 * A.index(ch) + (primer[i] if i < lag else s2 * A.index(pt[i - lag]) + constant)) % 26]
                   for i, ch in enumerate(pt))


def decode(ct, A, B, lag, s1, s2, constant, primer):
    pt = []
    for i, ch in enumerate(ct):
        key = primer[i] if i < lag else s2 * A.index(pt[i - lag]) + constant
        pt.append(A[(s1 * (B.index(ch) - key)) % 26])
    return "".join(pt)


def main():
    pt1 = "".join(ch for ch in TEXT if ch in AZ)
    permutation = str.maketrans("HW", "WH")
    pt2 = pt1.translate(permutation)
    assert len(pt1) == len(pt2) == 97 and pt1.count("H") == 1 and "W" not in pt1
    assert sum(a != b for a, b in zip(pt1, pt2)) == 1
    rng = random.Random(202612190103)
    witnesses = []
    for lag, (s1, s2) in itertools.product((1, 3, 5), itertools.product((-1, 1), repeat=2)):
        A1, B = "".join(rng.sample(AZ, 26)), "".join(rng.sample(AZ, 26))
        A2 = A1.translate(permutation)
        constant = rng.randrange(26)
        primer = [rng.randrange(26) for _ in range(lag)]
        ct1 = encode(pt1, A1, B, lag, s1, s2, constant, primer)
        ct2 = encode(pt2, A2, B, lag, s1, s2, constant, primer)
        assert ct1 == ct2
        assert decode(ct1, A1, B, lag, s1, s2, constant, primer) == pt1
        assert decode(ct1, A2, B, lag, s1, s2, constant, primer) == pt2
        witnesses.append({"L": lag, "s1": s1, "s2": s2, "A1": A1, "A2": A2,
                          "B": B, "constant": constant, "primer": primer, "ciphertext": ct1,
                          "same_ciphertext_all_97": True, "both_inverse_witnesses": True})
    report = {"scope": "Synthetic nonuniqueness witness; no K4 input or inference",
              "prose_1": TEXT, "prose_2": TEXT.translate(permutation),
              "plaintext_1": pt1, "plaintext_2": pt2, "positions_different": 1,
              "mechanism": "F=A, plaintext relabelling absorbed into the free plaintext alphabet",
              "seed": 202612190103, "witnesses": witnesses,
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (Path(__file__).parent / "NONUNIQUENESS_WITNESSES.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"witnesses": len(witnesses), "length": len(pt1), "different_letters": 1,
                      "full_ciphertext_equal": True, "both_inverse_witnesses": True}))


if __name__ == "__main__":
    main()
