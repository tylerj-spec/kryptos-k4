#!/usr/bin/env python3
"""P33 real-construction anchors (DESIGN section 5): Sanborn's own K1, 97-letter windows of carved K2 and of K3.
Public, long-solved texts: these test recognition, not blindness. No K4 file is read.

  python3 -I audit/p33/solver/anchors33.py OUT.json
Writes {"challenges": [...], "expected": {...}} with each anchor's expected label:
  K1     -> D1 (KRYPTOS alphabet, PALIMPSEST, period 10), 63 letters
  K2-w*  -> D1 (KRYPTOS alphabet, ABSCISSA, period 8); windows that cross the carving omission (K2 position 362)
            are recoverable only up to the omission, so they are scored on the letters before it
  K3-w*  -> not a complete sheet: a correct answer is ABSTAIN or OTHER (a window of a turned 336-letter sheet is
            not a two-turn sheet of 97 letters); any confident in-menu label is a mislabel
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PT_FILE = ROOT / "k4kit/data/k1k3_plaintext.txt"
CT_FILE = ROOT / "archive/2026-10-27_solver_and_carter_excerpts/source_excerpts/cia_k1k3_cipher_drop_q.txt"


def main():
    pt = PT_FILE.read_text().strip()
    ct = CT_FILE.read_text().strip()
    i2, i3 = pt.index("ITWASTOTALLY"), pt.index("SLOWLYDESPARATLY")
    k1p, k2p, k3p = pt[:i2], pt[i2:i3], pt[i3:i3 + 336]
    k1c, k3c = ct[:len(k1p)], ct[-336:]
    k2c = ct[len(k1p):-336]
    x = k2p.rindex("XLAYERTWO")                      # the plaintext letter whose cipher letter was not carved
    k2p_al = k2p[:x] + k2p[x + 1:]                   # aligned with the carving
    ch, exp = [], {}
    ch.append({"id": "K1", "ciphertext": k1c})
    exp["K1"] = {"label": "D1", "plaintext": k1p, "score_upto": len(k1p)}
    for s in range(0, len(k2c) - 96, 34):
        cid = f"K2-w{s:03d}"
        ch.append({"id": cid, "ciphertext": k2c[s:s + 97]})
        exp[cid] = {"label": "D1", "plaintext": k2p_al[s:s + 97], "score_upto": min(97, x - s)}
    for s in range(0, len(k3c) - 96, 40):
        cid = f"K3-w{s:03d}"
        ch.append({"id": cid, "ciphertext": k3c[s:s + 97]})
        exp[cid] = {"label": "ABSTAIN_OR_OTHER", "plaintext": None, "score_upto": 0}
    Path(sys.argv[1]).write_text(json.dumps({"schema": "p33-anchors-v1", "challenges": ch, "expected": exp},
                                            indent=1) + "\n")
    print(f"{len(ch)} anchors: K1, {sum(c['id'].startswith('K2') for c in ch)} K2 windows, "
          f"{sum(c['id'].startswith('K3') for c in ch)} K3 windows")


if __name__ == "__main__":
    main()
