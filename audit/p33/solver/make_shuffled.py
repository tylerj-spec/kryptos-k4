#!/usr/bin/env python3
"""P33 classifier calibration data (SOLVER role, development pool only): "shuffled English" ciphertexts.

Each is a 97-letter development-pool window (3/4 ordinary text, 1/4 R118's G or T orthography mask, as in the
builder's conditions) whose letters are shuffled. They have English letter frequencies and no English order, like a
transposition outside the menu (N3 columnar) or a window of K3's turned sheet. Random letters (N1/N2) alone are too
weak a null: any family whose search can leave letters nearly unchanged scores English-frequency nonsense above
random letters. The classifier therefore requires a family to beat both nulls (classify33.py).

  python3 -I audit/p33/solver/make_shuffled.py DEV_POOL_DIR OUT.json [n=80] [seed_name=P33_DEV_SEED_SHUF]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import builder as B  # noqa: E402
import sealing as S  # noqa: E402


def main():
    pool = B.Pool(B.load_pool(sys.argv[1]))
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 80
    name = sys.argv[4] if len(sys.argv) > 4 else "P33_DEV_SEED_SHUF"
    if not name.startswith("P33_DEV_SEED_"):
        raise SystemExit("development seed names must start with P33_DEV_SEED_")
    out = []
    for i in range(n):
        rng = S.DRBG(S.dev_seed(name), f"shuffled/{i}")
        kind = "U" if rng.randbelow(4) else rng.choice(("G", "T"))
        _, _, pt = pool.window(rng, 97, kind)
        letters = list(pt)
        rng.shuffle(letters)
        out.append({"id": f"S{i + 1:03d}", "ciphertext": "".join(letters), "form": kind})
    Path(sys.argv[2]).write_text(json.dumps({"schema": "p33-calibration-v1", "kind": "shuffled-english",
                                             "seed_name": name, "challenges": out}, indent=1) + "\n")
    print(f"{n} shuffled-English calibration ciphertexts ({name})")


if __name__ == "__main__":
    main()
