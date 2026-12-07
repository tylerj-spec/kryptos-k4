#!/usr/bin/env python3
"""P31 executable witnesses: construction facts re-derived from K1-K3 only.

No K4 ciphertext, plaintext, position or clue is read or used here. Inputs are the
pinned K1-K3 plaintext (k4kit/data/k1k3_plaintext.txt) and the CIA K1-K3 ciphertext
transcription with question marks dropped (archive/.../cia_k1k3_cipher_drop_q.txt).

Each witness prints PASS/FAIL. Exit status is 0 only if every witness passes.
Run:  python3 -I audit/p31/verify_p31.py
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PT_FILE = ROOT / "k4kit/data/k1k3_plaintext.txt"
CT_FILE = ROOT / "archive/2026-10-27_solver_and_carter_excerpts/source_excerpts/cia_k1k3_cipher_drop_q.txt"
KA = "KRYPTOSABCDEFGHIJLMNQUVWXZ"   # the alphabet of the sculpture's tableau rows


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def enc(p, k):
    """KRYPTOS-tableau Vigenere (Quagmire III): row = key letter, column = plaintext letter."""
    return KA[(KA.index(p) + KA.index(k)) % 26]


def dec(c, k):
    return KA[(KA.index(c) - KA.index(k)) % 26]


def rotate_cw(seq, width):
    """Write seq in rows of `width`, turn the sheet a quarter clockwise, read the new rows.

    A clockwise quarter turn makes column i (read bottom to top) the new row i.
    """
    rows = len(seq) // width
    assert rows * width == len(seq), "sheet must be complete"
    grid = [seq[r * width:(r + 1) * width] for r in range(rows)]
    return "".join(grid[rows - 1 - j][i] for i in range(width) for j in range(rows))


def main():
    pt = PT_FILE.read_text().strip()
    ct = CT_FILE.read_text().strip()
    assert pt.isalpha() and ct.isalpha()
    i2 = pt.index("ITWASTOTALLY")
    i3 = pt.index("SLOWLYDESPARATLY")
    k1_pt, k2_pt, k3_pt = pt[:i2], pt[i2:i3], pt[i3:i3 + 336]
    k1_ct = ct[:len(k1_pt)]
    k3_ct = ct[-336:]
    k2_ct = ct[len(k1_pt):-336]
    out = {"inputs": {"pt_file": str(PT_FILE.relative_to(ROOT)), "pt_sha256": sha(PT_FILE),
                      "ct_file": str(CT_FILE.relative_to(ROOT)), "ct_sha256": sha(CT_FILE),
                      "lengths": {"K1": len(k1_pt), "K2_pt": len(k2_pt), "K2_ct": len(k2_ct),
                                  "K3": len(k3_pt)}},
           "witnesses": {}}
    W = out["witnesses"]

    # W1. K1 = KRYPTOS-tableau Vigenere, key PALIMPSEST repeated, phase 0.
    key = "PALIMPSEST"
    w1 = "".join(enc(p, key[i % 10]) for i, p in enumerate(k1_pt))
    W["W1_K1_tableau_PALIMPSEST"] = (w1 == k1_ct)

    # W2. The IQLUSION letter: the carved letter is what ILLUSION gives with the key letter C
    # in place of S (the "PALIMPCEST" slip reported for Sanborn's published K1 chart).
    q = k1_pt.index("IQLUSION") + 1
    kq = key[q % 10]
    carved = k1_ct[q]
    W["W2_IQLUSION_equivalence"] = {
        "position_in_K1_1based": q + 1, "key_letter": kq, "carved": carved,
        "Q_with_key_S": enc("Q", kq), "L_with_key_C": enc("L", "C"), "L_with_key_S": enc("L", kq),
        "pass": kq == "S" and enc("Q", kq) == carved == enc("L", "C") and enc("L", kq) == "W"}

    # W3. K2 = same tableau, key ABSCISSA; the carving omits exactly one ciphertext letter,
    # the encryption of the X separator before LAYERTWO, and that letter is S.
    key2 = "ABSCISSA"
    full = "".join(enc(p, key2[i % 8]) for i, p in enumerate(k2_pt))
    x = k2_pt.rindex("XLAYERTWO")
    omitted = full[x]
    W["W3_K2_ABSCISSA_omitted_S"] = {
        "plaintext_len": len(k2_pt), "carved_len": len(k2_ct),
        "omitted_index_in_K2_1based": x + 1, "omitted_letter": omitted,
        "pass": len(full) == len(k2_ct) + 1 and full[:x] + full[x + 1:] == k2_ct and omitted == "S"}

    # W4. UNDERGRUUND: carved letter is the encryption of the written U; the key letter that
    # would turn O into the same carved letter is reported (no claim about the chart).
    u = k2_pt.index("UNDERGRUUND") + 7
    ku = key2[u % 8]
    W["W4_UNDERGRUUND"] = {
        "index_in_K2_1based": u + 1, "key_letter": ku, "carved": full[u],
        "U_with_key": enc("U", ku), "O_with_key": enc("O", ku),
        "key_needed_for_O": KA[(KA.index(full[u]) - KA.index("O")) % 26],
        "pass": enc("U", ku) == full[u] == k2_ct[u]}

    # W5. K3 = two clockwise quarter turns: rows of 42 (8 rows), then rows of 14 (24 rows).
    # Implemented here independently of r72/reconstruct.py.
    k3 = rotate_cw(rotate_cw(k3_pt, 42), 14)
    W["W5_K3_two_quarter_turns_42_then_14"] = (k3 == k3_ct)

    # W6. K3 has no substitution: its letter multiset equals the plaintext's, so the
    # DESPARATLY spelling must be in the text written on the sheet (or a later copy step).
    W["W6_K3_pure_transposition"] = (sorted(k3_pt) == sorted(k3_ct))

    ok = all((v if isinstance(v, bool) else v["pass"]) for v in W.values())
    out["all_pass"] = ok
    print(json.dumps(out, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
