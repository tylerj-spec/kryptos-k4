#!/usr/bin/env python3
"""R144 exact check (type B, counts only): Alberti-style stepped alphabets with one free alphabet.
  RQ (R88's model, every phase): s_i = d*floor((i+r)/n); side CA: c = W[A(p)+s]; side PA: A(c) = W[p] + s.
      A in AZ/KRY/PAL/ABS; d 1..25; n 1..96; r 0..n-1.
  RX (R87/R92/R93's single stepping rotor): W(E_in(p)+s) = E_out(c)+s; 16 contact pairs; d +-1; n 1..96; r 0..n-1.
Each published letter pins one entry of the free alphabet / wiring. Modes: E0, DROP, X-1, X+1, X-2, X+2 (carving slips
between the runs, state with the original position), Y-1, Y+1 (run B's state index one behind / ahead). Counts only."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "k4kit/pinning"))
import pinning_solver as PS  # noqa: E402

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def keyed(w):
    return "".join(dict.fromkeys(w + AZ))


ALPH = {"AZ": AZ, "KRY": keyed("KRYPTOS"), "PAL": keyed("PALIMPSEST"), "ABS": keyed("ABSCISSA")}
A4 = list(ALPH)
RANK = np.array([[ALPH[a].index(ch) for ch in AZ] for a in A4])          # (4, 26) letter -> rank
POS = PS.POS
RUN_B = PS.RUN_B
MODES = ["E0", "DROP", "X-1", "X+1", "X-2", "X+2", "Y-1", "Y+1"]
NS = range(1, 97)
D_RQ = np.arange(1, 26)
D_RX = np.array([1, -1])
N_RQ = 2 * 4 * 25 * sum(NS)          # 931,200
N_RX = 16 * 2 * sum(NS)              # 148,992


def indices(mode):
    """(cipher index, state index) per published position."""
    j = list(POS)
    t = list(POS)
    if mode[0] == "X":
        j = [x + int(mode[1:]) if x in RUN_B else x for x in POS]
    elif mode[0] == "Y":
        t = [x + int(mode[1:]) if x in RUN_B else x for x in POS]
    return np.array(j), np.array(t)


def counts(ct, crib):
    """{mode: {'RQ_CA': n, 'RQ_PA': n, 'RX': n, 'RQ_phase0': n, 'RQ_phase_gt0': n, 'RX_phase0': n, 'RX_phase_gt0': n,
    'TOTAL': n}}. Counts only."""
    c_all = np.array([AZ.index(ch) for ch in ct])
    p = np.array([AZ.index(crib[i]) for i in POS])
    out = {}
    for mode in MODES:
        j, t = indices("E0" if mode == "DROP" else mode)
        c = c_all[j]
        row = {k: 0 for k in ("RQ_CA", "RQ_PA", "RX", "RQ_phase0", "RQ_phase_gt0", "RX_phase0", "RX_phase_gt0")}
        for n in NS:
            r = np.arange(n)[:, None]
            blk = (t[None, :] + r) // n                                   # (n, 24)
            # RQ: s = d * blk, d 1..25 -> (25, n, 24)
            s = (D_RQ[:, None, None] * blk[None]) % 26
            A_p, A_c = RANK[:, p], RANK[:, c]                             # (4, 24)
            node_ca = (A_p[:, None, None, :] + s[None]) % 26              # (4, 25, n, 24)
            val_ca = np.broadcast_to(c, node_ca.shape)
            node_pa = np.broadcast_to(p, node_ca.shape)
            val_pa = (A_c[:, None, None, :] - s[None]) % 26
            for side, nd, vl in (("RQ_CA", node_ca, val_ca), ("RQ_PA", node_pa, val_pa)):
                e0, dr = PS.fast_feasible(nd.reshape(-1, 24), vl.reshape(-1, 24))
                ok = (dr if mode == "DROP" else e0).reshape(4, 25, n)
                row[side] += int(ok.sum())
                row["RQ_phase0"] += int(ok[:, :, 0].sum())
                row["RQ_phase_gt0"] += int(ok[:, :, 1:].sum())
            # RX: s = d * blk, d +-1 -> (2, n, 24); 16 contact pairs
            s2 = (D_RX[:, None, None] * blk[None]) % 26
            nd = (RANK[:, None, None, None, p] + s2[None, None]) % 26      # (4 ein, 1, 2, n, 24)
            vl = (RANK[:, c][None, :, None, None, :] + s2[None, None]) % 26  # (1, 4 eout, 2, n, 24)
            nd, vl = np.broadcast_arrays(nd, vl)                              # (4, 4, 2, n, 24)
            e0, dr = PS.fast_feasible(nd.reshape(-1, 24), vl.reshape(-1, 24))
            ok = (dr if mode == "DROP" else e0).reshape(4, 4, 2, n)
            row["RX"] += int(ok.sum())
            row["RX_phase0"] += int(ok[..., 0].sum())
            row["RX_phase_gt0"] += int(ok[..., 1:].sum())
        row["TOTAL"] = row["RQ_CA"] + row["RQ_PA"] + row["RX"]
        out[mode] = row
    return out


def status_one(ct, crib, mode, fam, a, b, d, n, r):
    """Main-path status of one setting. fam 'RQ_CA'/'RQ_PA': a = alphabet name; fam 'RX': a = E_in, b = E_out."""
    c_all = np.array([AZ.index(ch) for ch in ct])
    p = np.array([AZ.index(crib[i]) for i in POS])
    j, t = indices("E0" if mode == "DROP" else mode)
    c = c_all[j]
    s = (d * ((t + r) // n)) % 26
    if fam == "RQ_CA":
        nd, vl = (RANK[A4.index(a)][p] + s) % 26, c
    elif fam == "RQ_PA":
        nd, vl = p, (RANK[A4.index(a)][c] - s) % 26
    else:
        nd, vl = (RANK[A4.index(a)][p] + s) % 26, (RANK[A4.index(b)][c] + s) % 26
    e0, dr = PS.fast_feasible(np.array([nd]), np.array([vl]))
    return bool((dr if mode == "DROP" else e0)[0])
